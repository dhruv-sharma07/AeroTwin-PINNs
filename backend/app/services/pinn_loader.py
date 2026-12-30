"""Lightweight pure-Python loader for trained PyTorch MLP PINN checkpoints (.pth)."""

from collections import OrderedDict
from functools import lru_cache
import io
import json
import math
from pathlib import Path
import pickle
import struct
import zipfile

DEFAULT_TEMP_MEAN_C = 500.0
DEFAULT_TEMP_STD_C = 50.0


class _CheckpointUnpickler(pickle.Unpickler):
    """Restricted unpickler reading only OrderedDict tensor layouts from PyTorch zip checkpoints."""

    def persistent_load(self, pid: tuple) -> tuple:
        return pid

    def find_class(self, module: str, name: str):
        if (module, name) == ("collections", "OrderedDict"):
            return OrderedDict
        if (module, name) == ("torch._utils", "_rebuild_tensor_v2"):
            return lambda storage, storage_offset, size, stride, requires_grad, hooks=None: {
                "storage": storage,
                "offset": storage_offset,
                "size": tuple(size),
                "stride": tuple(stride),
            }
        if (module, name) == ("torch", "FloatStorage"):
            return ("<f", 4)
        if (module, name) == ("torch", "DoubleStorage"):
            return ("<d", 8)
        raise pickle.UnpicklingError(f"Unsupported global in checkpoint: {module}.{name}")


def _decode_storage_values(
    archive: zipfile.ZipFile,
    archive_root: str,
    tensor_meta: dict,
) -> list[float]:
    storage = tensor_meta["storage"]
    _, fmt_info, storage_key, _, _ = storage
    fmt_char, itemsize = fmt_info
    raw_bytes = archive.read(f"{archive_root}/data/{storage_key}")
    count = len(raw_bytes) // itemsize
    return list(struct.unpack("<" + fmt_char[-1] * count, raw_bytes))


class LoadedPINNModel:
    """In-memory evaluator for a 4-input PyTorch sequential Tanh MLP checkpoint."""

    def __init__(
        self,
        checkpoint_path: str,
        layers: list[tuple[list[list[float]], list[float]]],
        normalization: dict | None = None,
    ) -> None:
        self.checkpoint_path = checkpoint_path
        self.layers = layers
        self.normalization = normalization
        self.normalization_mode = (
            "zscore-json" if normalization is not None else "pinn-model-default"
        )
        self.parameter_count = sum(
            len(weights) * len(weights[0]) + len(biases)
            for weights, biases in layers
        )

    def _raw_forward(self, x: float, y: float, z: float, t: float) -> float:
        if self.normalization is not None:
            means = self.normalization["input_mean"]
            stds = self.normalization["input_std"]
            vec = [
                (val - mean) / (std if std != 0 else 1.0)
                for val, mean, std in zip((x, y, z, t), means, stds)
            ]
        else:
            vec = [float(x), float(y), float(z), float(t)]

        last_layer_idx = len(self.layers) - 1
        for idx, (weights, biases) in enumerate(self.layers):
            is_hidden = idx < last_layer_idx
            next_vec: list[float] = []
            for row, bias in zip(weights, biases):
                total = bias + sum(w * v for w, v in zip(row, vec))
                next_vec.append(math.tanh(total) if is_hidden else total)
            vec = next_vec
        return vec[0]

    def predict_raw_celsius(self, x: float, y: float, z: float, t: float) -> float:
        """Return unrounded predicted turbine temperature in degrees Celsius."""
        raw_out = self._raw_forward(x, y, z, t)
        if self.normalization is not None:
            return (
                raw_out * float(self.normalization["temperature_std"])
                + float(self.normalization["temperature_mean"])
            )
        return raw_out * DEFAULT_TEMP_STD_C + DEFAULT_TEMP_MEAN_C

    def predict_raw_kelvin(self, x: float, y: float, z: float, t: float) -> float:
        """Return unrounded predicted turbine temperature in Kelvin."""
        return self.predict_raw_celsius(x, y, z, t) + 273.15

    def predict_celsius(self, x: float, y: float, z: float, t: float) -> float:
        """Return predicted turbine temperature in degrees Celsius."""
        return round(self.predict_raw_celsius(x, y, z, t), 3)

    def predict_kelvin(self, x: float, y: float, z: float, t: float) -> float:
        """Return predicted turbine temperature in Kelvin."""
        return round(self.predict_raw_kelvin(x, y, z, t), 3)


def _extract_linear_layers(
    archive: zipfile.ZipFile,
    archive_root: str,
    state_dict: OrderedDict,
) -> list[tuple[list[list[float]], list[float]]]:
    grouped: dict[str, dict[str, dict]] = OrderedDict()
    for param_name, tensor_meta in state_dict.items():
        if "." not in param_name:
            continue
        prefix, kind = param_name.rsplit(".", 1)
        if kind not in {"weight", "bias"}:
            continue
        grouped.setdefault(prefix, {})[kind] = tensor_meta

    layers: list[tuple[list[list[float]], list[float]]] = []
    for prefix, parts in grouped.items():
        if "weight" not in parts or "bias" not in parts:
            raise ValueError(f"Incomplete linear layer parameters for '{prefix}'")

        w_meta = parts["weight"]
        b_meta = parts["bias"]
        if len(w_meta["size"]) != 2 or len(b_meta["size"]) != 1:
            raise ValueError(f"Unexpected tensor rank for layer '{prefix}'")

        out_dim, in_dim = w_meta["size"]
        w_vals = _decode_storage_values(archive, archive_root, w_meta)
        b_vals = _decode_storage_values(archive, archive_root, b_meta)

        w_offset = w_meta["offset"]
        w_stride_r, w_stride_c = w_meta["stride"]
        weights = [
            [w_vals[w_offset + r * w_stride_r + c * w_stride_c] for c in range(in_dim)]
            for r in range(out_dim)
        ]

        b_offset = b_meta["offset"]
        b_stride = b_meta["stride"][0]
        biases = [b_vals[b_offset + r * b_stride] for r in range(out_dim)]
        layers.append((weights, biases))

    if not layers:
        raise ValueError("No linear layers found in checkpoint")
    return layers


@lru_cache(maxsize=4)
def load_pinn_model(
    checkpoint_path_str: str,
    normalization_path_str: str | None = None,
) -> LoadedPINNModel:
    """Load and cache a PyTorch sequential MLP checkpoint from disk."""
    checkpoint_path = Path(checkpoint_path_str)
    if not checkpoint_path.is_file():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    with zipfile.ZipFile(checkpoint_path, "r") as archive:
        pkl_members = [name for name in archive.namelist() if name.endswith("/data.pkl")]
        if not pkl_members:
            raise ValueError(f"Invalid PyTorch zip archive (missing data.pkl): {checkpoint_path}")
        archive_root = pkl_members[0].rsplit("/", 1)[0]
        state_dict = _CheckpointUnpickler(io.BytesIO(archive.read(pkl_members[0]))).load()
        layers = _extract_linear_layers(archive, archive_root, state_dict)

    normalization = None
    if normalization_path_str:
        norm_path = Path(normalization_path_str)
        if norm_path.is_file():
            with norm_path.open("r", encoding="utf-8") as f:
                normalization = json.load(f)

    return LoadedPINNModel(
        checkpoint_path=checkpoint_path.as_posix(),
        layers=layers,
        normalization=normalization,
    )
