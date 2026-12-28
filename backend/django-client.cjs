// Explicit empty values prevent Vite from loading Supabase credentials from .env.
for (const prefix of ["", "VITE_"]) {
  for (const key of ["URL", "PROJECT_ID", "PUBLISHABLE_KEY", "ANON_KEY", "SERVICE_ROLE_KEY"]) {
    process.env[prefix + "SUPABASE_" + key] = "";
  }
}
process.env.VITE_API_BASE_URL = "http://127.0.0.1:8000/api";
if (require.main === module) {
  process.argv = [process.execPath, "vite", "dev", "--port", "8080", "--strictPort"];
  import("../node_modules/vite/bin/vite.js");
}
