import { defineConfig } from '@hey-api/openapi-ts';

export default defineConfig({
  // Point to your running FastAPI server's OpenAPI schema
  input: 'http://127.0.0.1:8000/openapi.json',
  
  // Output directory
  output: 'src/api/generated',

  // Plugins for enhanced functionality
  plugins: [
    // Use Fetch API client
    '@hey-api/client-fetch',
  ],
});