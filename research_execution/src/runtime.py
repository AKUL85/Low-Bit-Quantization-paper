"""Runtime measurements shared by technical execution paths."""
import sys

import torch


def runtime_usage(device):
    try:
        import resource
    except ImportError:
        rss = None
    else:
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform != "darwin":
            rss *= 1024
    peak_cuda = torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None
    return {"peak_process_rss_bytes": rss, "peak_cuda_tensor_bytes": peak_cuda}
