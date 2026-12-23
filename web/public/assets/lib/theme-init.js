// Runs before the first paint, so it is no module. theme.js owns the choice.
try {
  const theme = localStorage.getItem('csolar-theme');
  if (theme === 'light' || theme === 'dark') document.documentElement.dataset.theme = theme;
} catch {
  // Blocked storage: follow the device.
}
