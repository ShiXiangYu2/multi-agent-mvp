import ky from 'ky';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

function getToken(): string | null {
  return localStorage.getItem('platform_token');
}

export const apiClient = ky.create({
  prefix: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
  hooks: {
    beforeRequest: [
      (state) => {
        const token = getToken();
        if (token) {
          state.request.headers.set('Authorization', `Bearer ${token}`);
        }
      },
    ],
    afterResponse: [
      (state) => {
        if (state.response.status === 401) {
          localStorage.removeItem('platform_token');
          window.location.reload();
        }
        return state.response;
      },
    ],
  },
  retry: {
    limit: 2,
    methods: ['get', 'put', 'delete'],
    statusCodes: [408, 429, 500, 502, 503],
  },
});
