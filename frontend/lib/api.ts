const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// User interface
export interface User {
  id: number;
  name: string;
  email: string;
}

// Login response
export interface LoginResponse {
  access_token: string;
  token_type: string;
}

// Register user
export async function registerUser(data: {
  name: string;
  email: string;
  password: string;
}): Promise<User> {
  const response = await fetch(`${API_URL}/users`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  const result = await response.json();

  if (!response.ok) {
    throw new Error(result.detail || "Registration failed");
  }

  return result;
}

// Login user
export async function loginUser(
  email: string,
  password: string
): Promise<LoginResponse> {
  const formData = new URLSearchParams();

  formData.append("username", email);
  formData.append("password", password);

  const response = await fetch(`${API_URL}/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: formData.toString(),
  });

  const result = await response.json();

  if (!response.ok) {
    throw new Error(result.detail || "Login failed");
  }

  return result;
}

// Get authentication headers
export function getAuthHeaders() {
  const token = localStorage.getItem("aura_token");

  return {
    Authorization: `Bearer ${token}`,
    "Content-Type": "application/json",
  };
}