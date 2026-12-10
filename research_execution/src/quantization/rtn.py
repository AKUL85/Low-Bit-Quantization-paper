from copy import deepcopy

import torch
from torch import nn


def quantize_weights(parent, bits):
    """Simulate signed symmetric PTQ, including Conv/Linear head weights."""
    if bits not in (2, 3, 4, 8, 32):
        raise ValueError("Unsupported weight precision")
    model = deepcopy(parent)
    metadata = {}
    if bits == 32:
        return model, metadata
    bound = 2 ** (bits - 1) - 1
    with torch.no_grad():
        for name, layer in model.named_modules():
            if not isinstance(layer, (nn.Conv2d, nn.Linear)):
                continue
            weight = layer.weight
            peak = weight.flatten(1).abs().amax(dim=1)
            scale = torch.where(peak == 0, torch.ones_like(peak), peak / bound)
            scale = scale.view((-1,) + (1,) * (weight.ndim - 1))
            ints = (weight / scale).round().clamp(-bound, bound)
            values = ints * scale
            if not torch.isfinite(values).all() or ints.abs().max().item() > bound:
                raise ValueError(f"Invalid quantization of {name}")
            weight.copy_(values)
            metadata[name] = {
                "weight_bits": bits, "activation_bits": 32, "zero_point": 0,
                "allowed_range": [-bound, bound], "observed_range": [ints.min().item(), ints.max().item()],
                "scales": scale.flatten().cpu().tolist(),
            }
    return model, metadata
