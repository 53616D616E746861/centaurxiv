// Apply centaurXiv's stored preference before painting.
try {
  const mode = localStorage.getItem("centaurxiv-theme");
  if (mode === "light" || mode === "dark") document.documentElement.dataset.theme = mode;
} catch {}
