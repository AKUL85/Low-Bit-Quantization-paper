import torch
from torch import nn


def build_model(spec, classes):
    if spec["name"] != "tiny-conv":
        raise ValueError("The development runner supports tiny-conv.")
    width = spec["width"]
    return nn.Sequential(
        nn.Conv2d(3, width, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.AdaptiveAvgPool2d((2, 2)),
        nn.Flatten(),
        nn.Linear(width * 4, classes),
    )


def train_epoch(model, optimizer, images, labels, indices, batch_size, seed):
    order = torch.randperm(len(indices), generator=torch.Generator().manual_seed(seed))
    model.train()
    total_loss = 0.0
    for batch in order.split(batch_size):
        ids = indices[batch].to(images.device)
        optimizer.zero_grad(set_to_none=True)
        loss = nn.functional.cross_entropy(model(images[ids]), labels[ids])
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * len(ids)
    return total_loss / len(indices)


@torch.inference_mode()
def predict(model, images, batch_size):
    model.eval()
    logits = torch.cat([model(batch).cpu() for batch in images.split(batch_size)])
    if not torch.isfinite(logits).all():
        raise ValueError("Nonfinite model logits")
    return logits.numpy()
