// Proxy de desarrollo: /api → API local. Puerto configurable con NOSHOW_API_PORT (D94).
const puerto = process.env.NOSHOW_API_PORT || '8000';

module.exports = {
  '/api': {
    target: `http://localhost:${puerto}`,
    secure: false,
    changeOrigin: true,
  },
};
