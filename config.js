// Set this to an HTTPS backend URL for the published site.
// GitHub Actions can supply it through the RESUME_FIT_API_URL repository variable.
window.RESUME_FIT_API_URL = ["localhost", "127.0.0.1"].includes(window.location.hostname)
  ? "http://127.0.0.1:8000"
  : "https://extending-routine-resource-rev.trycloudflare.com";
