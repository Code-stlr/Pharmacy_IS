import { afterEach, expect, test, vi } from "vitest";
import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import * as neon from "./neon";
import "./i18n";
import i18n from "./i18n";
import App from "./App";
import { MemoryRouter } from "react-router-dom";
import { messages } from "./locales";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  void i18n.changeLanguage("en");
});
function loggedOut() {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockImplementation(async (url: string) =>
        url.includes("auth/me")
          ? { ok: false, status: 403, json: async () => ({}) }
          : { ok: true, json: async () => ({ csrfToken: "test" }) },
      ),
  );
}
function RoutedApp() {
  return (
    <MemoryRouter>
      <App />
    </MemoryRouter>
  );
}
test("login screen switches language to Kazakh", async () => {
  loggedOut();
  render(<RoutedApp />);
  expect(
    await screen.findByRole("button", { name: "Sign in" }),
  ).toBeInTheDocument();
  fireEvent.mouseDown(screen.getByRole("combobox"));
  fireEvent.click(screen.getByRole("option", { name: "Қазақша" }));
  expect(
    await screen.findByRole("button", { name: "Кіру" }),
  ).toBeInTheDocument();
  expect(document.documentElement.lang).toBe("kk");
});
test("registration shows required patient fields", async () => {
  loggedOut();
  render(<RoutedApp />);
  fireEvent.click(
    await screen.findByRole("button", { name: "Create account" }),
  );
  expect(screen.getByLabelText(/Full name/)).toBeRequired();
  expect(screen.getByLabelText(/Birth date/)).toBeRequired();
  expect(screen.getByLabelText(/Confirm password/)).toBeRequired();
});
test("patient navigation excludes inventory and dispensing actions", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockImplementation(async (url: string) => ({
      ok: true,
      json: async () =>
        url.includes("auth/me")
          ? {
              id: 1,
              username: "patient",
              role: "Patient",
              first_name: "",
              last_name: "",
              email: "",
            }
          : [],
    })),
  );
  render(<RoutedApp />);
  expect(await screen.findByText("patient · Patient")).toBeInTheDocument();
  expect(
    screen.queryByRole("link", { name: "Dispense" }),
  ).not.toBeInTheDocument();
  expect(
    screen.queryByRole("link", { name: "Inventory batches" }),
  ).not.toBeInTheDocument();
});
test("all dictionaries have identical keys and no empty values", () => {
  const keys = Object.keys(messages.en).sort();
  for (const dictionary of Object.values(messages)) {
    expect(Object.keys(dictionary).sort()).toEqual(keys);
    expect(
      Object.values(dictionary).every((value) => value.trim().length > 0),
    ).toBe(true);
  }
});

test.each(["Patient", "Pharmacist", "Admin"])("only patients see account deletion on the %s profile", async (role) => {
  const fetchApi = vi.fn(async (url: string) => response(url.endsWith("auth/me/")
    ? { id: 9, username: "profile-user", first_name: "Profile", last_name: "", email: "patient@example.test", role, active_branch: null }
    : []));
  vi.stubGlobal("fetch", fetchApi);
  render(<MemoryRouter initialEntries={["/profile"]}><App /></MemoryRouter>);
  await screen.findByRole("heading", { name: "Profile" });
  if (role === "Patient") {
    fireEvent.click(screen.getByRole("button", { name: "Delete my account" }));
    expect(screen.getByRole("dialog", { name: "Delete my account" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
  } else {
    expect(screen.queryByRole("button", { name: "Delete my account" })).not.toBeInTheDocument();
  }
  expect(fetchApi.mock.calls.some(([url]) => /\/(patients|batches|stock|prescriptions|dispensings)\//.test(url))).toBe(false);
});

const mainBranch = { id: 1, code: "MAIN", name: "Main Branch", is_active: true };
const northBranch = { id: 2, code: "NORTH", name: "North Branch", is_active: true };
const staffUser = { id: 1, username: "staff", first_name: "", last_name: "", email: "" };
const response = (body: unknown) => ({ ok: true, json: async () => body });

test("sign out during a workspace load leaves sign in available", async () => {
  const fetchApi = vi.fn(async (url: string) => {
    if (url.endsWith("auth/me/"))
      return response({ ...staffUser, role: "Pharmacist", active_branch: mainBranch });
    if (url.endsWith("auth/csrf/")) return response({ csrfToken: "test" });
    if (url.endsWith("auth/logout/")) return response({ status: "ok" });
    if (url.endsWith("batches/")) return new Promise<never>(() => {});
    return response([]);
  });
  vi.stubGlobal("fetch", fetchApi);
  render(<RoutedApp />);
  const signOut = await screen.findByRole("button", { name: "Sign out" });
  await waitFor(() => expect(fetchApi).toHaveBeenCalledWith("/api/batches/", expect.anything()));
  fireEvent.click(signOut);
  expect(await screen.findByRole("button", { name: "Sign in" })).toBeEnabled();
});

test("admin branch switches replace visible stock and pin requests to that branch", async () => {
  const fetchApi = vi.fn(async (url: string, options?: RequestInit) => {
    if (url.endsWith("auth/me/"))
      return response({ ...staffUser, role: "Admin", active_branch: mainBranch });
    if (url.endsWith("auth/branch/"))
      return response({ ...staffUser, role: "Admin", active_branch: northBranch });
    if (url.endsWith("auth/csrf/")) return response({ csrfToken: "test" });
    if (url.endsWith("branches/")) return response([mainBranch, northBranch]);
    if (url.startsWith("/api/batches/")) {
      const branch = new Headers(options?.headers).get("X-Pharmacy-Branch");
      return response([{ id: 1, lot_number: branch === "2" ? "NORTH-LOT" : "MAIN-LOT" }]);
    }
    return response([]);
  });
  vi.stubGlobal("fetch", fetchApi);
  render(<MemoryRouter initialEntries={["/batches"]}><App /></MemoryRouter>);
  expect(await screen.findByText("MAIN-LOT")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: /Switch branch.*Main Branch/ }));
  fireEvent.click(screen.getByRole("menuitem", { name: "North Branch · NORTH" }));
  expect(await screen.findByText("NORTH-LOT")).toBeInTheDocument();
  expect(screen.queryByText("MAIN-LOT")).not.toBeInTheDocument();
  expect(fetchApi).toHaveBeenCalledWith("/api/batches/?search=", expect.objectContaining({
    headers: expect.objectContaining({ "X-Pharmacy-Branch": "2" }),
  }));
});

test("restoring a Neon session after switching branches preserves loaded categories", async () => {
  vi.spyOn(neon, "authConfiguration").mockResolvedValueOnce({ neonAuthUrl: "https://auth.example.test" });
  let activeBranch = mainBranch;
  const fetchApi = vi.fn(async (url: string) => {
    if (url.endsWith("auth/me/"))
      return response({ ...staffUser, role: "Admin", active_branch: activeBranch });
    if (url.endsWith("auth/branch/")) {
      activeBranch = northBranch;
      return response({ ...staffUser, role: "Admin", active_branch: activeBranch });
    }
    if (url.endsWith("auth/csrf/")) return response({ csrfToken: "test" });
    if (url.endsWith("branches/")) return response([mainBranch, northBranch]);
    if (url.startsWith("/api/categories/")) return response([{ id: 1, name: "Antibiotics" }]);
    return response([]);
  });
  vi.stubGlobal("fetch", fetchApi);
  render(<MemoryRouter initialEntries={["/categories"]}><App /></MemoryRouter>);
  expect(await screen.findByText("Antibiotics")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: /Switch branch.*Main Branch/ }));
  fireEvent.click(screen.getByRole("menuitem", { name: "North Branch · NORTH" }));
  expect(await screen.findByText("Antibiotics")).toBeInTheDocument();
  await act(async () => {
    fireEvent.focus(window);
    await new Promise((resolve) => setTimeout(resolve, 20));
  });
  expect(screen.getByText("Antibiotics")).toBeInTheDocument();
});

test("pending category requests show loading rather than an empty database", async () => {
  let finish!: (value: ReturnType<typeof response>) => void;
  const pending = new Promise<ReturnType<typeof response>>((resolve) => { finish = resolve; });
  const fetchApi = vi.fn(async (url: string) => {
    if (url.endsWith("auth/me/"))
      return response({ ...staffUser, role: "Admin", active_branch: mainBranch });
    if (url.includes("categories/?")) return pending;
    return response([]);
  });
  vi.stubGlobal("fetch", fetchApi);
  render(<MemoryRouter initialEntries={["/categories"]}><App /></MemoryRouter>);
  await waitFor(() => expect(fetchApi).toHaveBeenCalledWith("/api/categories/?search=", expect.anything()));
  expect(screen.getByRole("status")).toHaveTextContent(/Loading/);
  expect(screen.queryByText("No records found")).not.toBeInTheDocument();
  expect(screen.queryByText("0 records")).not.toBeInTheDocument();
  await act(async () => { finish(response([{ id: 1, name: "Antibiotics" }])); });
  expect(await screen.findByText("Antibiotics")).toBeInTheDocument();
});

test("the patient directory combines search and preferred branch and can clear the filter", async () => {
  const patients = [
    { id: 1, full_name: "Main Patient", preferred_branch: 1 },
    { id: 2, full_name: "North Patient", preferred_branch: 2 },
  ];
  const fetchApi = vi.fn(async (path: string) => {
    if (path.endsWith("auth/me/"))
      return response({ ...staffUser, role: "Pharmacist", active_branch: mainBranch });
    if (path.endsWith("branches/")) return response([mainBranch, northBranch]);
    if (path.startsWith("/api/patients/")) {
      const branch = new URL(path, "http://localhost").searchParams.get("preferred_branch");
      return response(branch ? patients.filter((patient) => String(patient.preferred_branch) === branch) : patients);
    }
    return response([]);
  });
  vi.stubGlobal("fetch", fetchApi);
  render(<MemoryRouter initialEntries={["/patients"]}><App /></MemoryRouter>);
  expect(await screen.findByText("Main Patient")).toBeInTheDocument();

  fireEvent.change(screen.getByRole("textbox", { name: "Search" }), { target: { value: "Patient" } });
  const branchFilter = screen.getByRole("combobox", { name: "Preferred branch" });
  fireEvent.mouseDown(branchFilter);
  fireEvent.click(screen.getByRole("option", { name: "North Branch" }));
  await waitFor(() => expect(screen.queryByText("Main Patient")).not.toBeInTheDocument());
  expect(await screen.findByText("North Patient")).toBeInTheDocument();
  expect(fetchApi).toHaveBeenCalledWith("/api/patients/?search=Patient&preferred_branch=2", expect.anything());

  fireEvent.mouseDown(branchFilter);
  fireEvent.click(screen.getByRole("option", { name: "All branches" }));
  expect(await screen.findByText("Main Patient")).toBeInTheDocument();
});

test("patient detail loads shared allergies and dispensing from another branch", async () => {
  const patient = { id: 7, full_name: "Demo Patient", reference: "P-7", allergy_names: ["Aspirin"] };
  const fetchApi = vi.fn(async (url: string) => {
    if (url.endsWith("auth/me/"))
      return response({ ...staffUser, role: "Pharmacist", active_branch: northBranch });
    if (url.endsWith("patients/7/")) return response(patient);
    if (url.startsWith("/api/patients/")) return response([patient]);
    if (url.endsWith("dispensings/?patient=7"))
      return response([{ id: 9, branch_name: "Main Branch", medication_name: "Sample medication" }]);
    return response([]);
  });
  vi.stubGlobal("fetch", fetchApi);
  render(<MemoryRouter initialEntries={["/patients"]}><App /></MemoryRouter>);
  fireEvent.click(await screen.findByRole("button", { name: "View history" }));
  const history = within(screen.getByRole("dialog", { name: "Shared patient history" }));
  expect(await history.findByText("Main Branch")).toBeInTheDocument();
  expect(history.getByText(/Aspirin/)).toBeInTheDocument();
  expect(fetchApi).toHaveBeenCalledWith("/api/prescriptions/?patient=7", expect.objectContaining({
    headers: expect.objectContaining({ "X-Pharmacy-Branch": "2" }),
  }));
});
