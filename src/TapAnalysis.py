import numpy as np, matplotlib.pyplot as plt
# Vibe coded to see the npz file (not needed in the actual project, just for analyzing data)
X = np.load("taps.npz")["X"]
amp = X[:, :, 1]                                  # (N, 28)

# 1. A zoomed-in look at 150 samples; clip outliers so the colors aren't washed out
plt.figure(figsize=(12, 4))
plt.imshow(amp[:150].T, aspect="auto", origin="lower",
           vmax=np.percentile(amp, 99))
plt.xlabel("sample"); plt.ylabel("frame (0-27)"); plt.colorbar()

# 2. The average shape across all samples
m, s = amp.mean(0), amp.std(0)
plt.figure()
plt.plot(m); plt.fill_between(range(28), m - s, m + s, alpha=0.3)
plt.axvline(9, ls="--")                           # where the touch should be
plt.xlabel("frame"); plt.ylabel("mean amplitude")
plt.show()