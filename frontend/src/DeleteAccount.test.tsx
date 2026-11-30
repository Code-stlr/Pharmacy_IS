import { afterEach, expect, test, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import "./i18n";
import DeleteAccount from "./DeleteAccount";
import { api, ApiError } from "./api";

vi.mock("./api", async (original) => ({ ...await original<typeof import("./api")>(), api: vi.fn() }));
afterEach(() => { cleanup(); vi.resetAllMocks(); });

test("deletion requires typed confirmation and calls only the current-account endpoint", async () => {
  const deleted = vi.fn(), close = vi.fn();
  vi.mocked(api).mockResolvedValue({});
  render(<DeleteAccount confirmation="person@example.test" managed onClose={close} onDeleted={deleted} />);
  const remove = screen.getByRole("button", { name: "Delete my account" });
  expect(remove).toBeDisabled();
  expect(screen.getByText(/prescriptions and dispensing history stay/)).toBeInTheDocument();
  fireEvent.change(screen.getByLabelText(/Email/), { target: { value: "other@example.test" } });
  expect(remove).toBeDisabled();
  fireEvent.change(screen.getByLabelText(/Email/), { target: { value: "person@example.test" } });
  fireEvent.click(remove);
  await waitFor(() => expect(deleted).toHaveBeenCalledOnce());
  expect(api).toHaveBeenCalledWith("auth/account/", "DELETE", { confirmation: "person@example.test" });
});

test("failed deletion keeps the dialog and displays the recent-login requirement", async () => {
  const deleted = vi.fn();
  vi.mocked(api).mockRejectedValue(new ApiError("delete_recent_login_required"));
  render(<DeleteAccount confirmation="person@example.test" managed onClose={vi.fn()} onDeleted={deleted} />);
  fireEvent.change(screen.getByLabelText(/Email/), { target: { value: "person@example.test" } });
  fireEvent.click(screen.getByRole("button", { name: "Delete my account" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("sign out and sign in again");
  expect(deleted).not.toHaveBeenCalled();
});
