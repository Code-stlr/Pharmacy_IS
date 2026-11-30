import { neonHeaders } from "./neon";
export type RecordData = { id: number; [key: string]: any };
export type Branch = { id: number; code: string; name: string; is_active: boolean; address?: string; latitude?: string | number | null; longitude?: string | number | null };
export type User = {
  id: number;
  username: string;
  role: "Admin" | "Pharmacist" | "Patient" | null;
  first_name: string;
  last_name: string;
  email: string;
  active_branch: Branch | null;
};
export class ApiError extends Error {
  constructor(
    public code: string,
    public fields: string[] = [],
  ) {
    super(code);
  }
}
export async function api(
  path: string,
  method = "GET",
  data?: unknown,
  branchId?: number,
): Promise<any> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };

  if (branchId !== undefined) {
    headers["X-Pharmacy-Branch"] = String(branchId);
  }

  try {
    if (path !== "auth/email-status/") Object.assign(headers, await neonHeaders());
    if (method !== "GET") {
      const csrfRes = await fetch("/api/auth/csrf/", {
        credentials: "same-origin",
      });

      if (!csrfRes.ok) throw new ApiError("offline");

      headers["X-CSRFToken"] = (await csrfRes.json()).csrfToken;
    }

    const res = await fetch("/api/" + path, {
      method,
      credentials: "same-origin",
      headers,
      ...(data === undefined ? {} : { body: JSON.stringify(data) }),
    });

    const body = await res.json().catch(() => ({}));

    if (!res.ok) {
      console.error("API error:", {
        status: res.status,
        body,
      });

      throw new ApiError(
        typeof body.code === "string"
          ? body.code
          : res.status === 429
            ? "rateLimited"
            : res.status === 403 || res.status === 401
              ? "unauthorized"
              : "validation",
        Object.keys(body),
      );
    }

    return body;
  } catch (error) {
    console.error("API error:", error);

    if (error instanceof ApiError) throw error;

    throw new ApiError("offline");
  }
}
