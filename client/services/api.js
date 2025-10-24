// simple REST client
import axios from 'axios';
const BACKEND = process.env.BACKEND_URL || "http://localhost:8000";

export async function signup(nickname) {
  const res = await axios.post(`${BACKEND}/auth/signup`, { nickname });
  return res.data; // { access_token }
}

export async function me(token) {
  const res = await axios.get(`${BACKEND}/auth/me`, { params: { token }});
  return res.data;
}

export async function getLeaderboard() {
  const res = await axios.get(`${BACKEND}/leaderboard`);
  return res.data;
}
