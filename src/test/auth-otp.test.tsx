import { afterEach, expect, it, vi } from "vitest";
import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ForgotPage, VerifyPage, ResetPage, SuccessPage } from "@/components/auth/Recovery";
import { clearGrant, currentGrant, remember } from "@/lib/auth-flow";
import { Route as login } from "@/routes/login";
import { Route as registration } from "@/routes/register";
const navigate = vi.hoisted(() => vi.fn());
vi.mock("@tanstack/react-router", () => ({
  Link: ({ to, children }: { to: string; children: React.ReactNode }) => (
    <a href={to}>{children}</a>
  ),
  useNavigate: () => navigate,
  createFileRoute: () => (options: object) => ({ options }),
}));
vi.mock("@/components/game/LearningIsland", () => ({ LearningIsland: () => null }));
const email = "learner@example.org";
it("shows already verified only after the server identifies the signed-in user", async () => {
  localStorage.setItem("algosys.tokens", JSON.stringify({ access: "test", refresh: "test" }));
  send({ email });
  render(<VerifyPage flow="verification" />);
  expect(await screen.findByText("Email already verified")).toBeVisible();
});
const receipt = {
  challenge: "challenge",
  detail: "Check your inbox",
  expiresIn: 600,
  resendIn: 60,
};
const send = (data: object, status = 200) => {
  const fn = vi.fn().mockResolvedValue(Response.json(data, { status }));
  vi.stubGlobal("fetch", fn);
  return fn;
};
afterEach(() => {
  cleanup();
  clearGrant();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  navigate.mockClear();
  sessionStorage.clear();
  localStorage.clear();
});
function enter(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
}
function mount(element: React.ReactNode) {
  return render(<QueryClientProvider client={new QueryClient()}>{element}</QueryClientProvider>);
}
it("links login to recovery and resumes a pending account", async () => {
  const Login = login.options.component as () => React.ReactElement;
  send(receipt, 202);
  mount(<Login />);
  expect(screen.getByText("Forgot password?")).toHaveAttribute("href", "/forgot-password");
  enter("Email", email);
  enter("Password", "Sample-Test-972");
  fireEvent.click(screen.getByText("Log in"));
  await waitFor(() => expect(navigate).toHaveBeenCalledWith({ to: "/verify-email" }));
  expect(localStorage.length).toBe(0);
});
it("opens verification after registration without submitting credentials to login", async () => {
  const Register = registration.options.component as () => React.ReactElement;
  const post = send(receipt, 202);
  mount(<Register />);
  enter("Full name", "Ada");
  enter("Email", email);
  enter("Password", "Sample-Test-972");
  enter("Confirm password", "Sample-Test-972");
  fireEvent.click(screen.getByText("Create account"));
  await waitFor(() => expect(navigate).toHaveBeenCalledWith({ to: "/verify-email" }));
  expect(post).toHaveBeenCalledTimes(1);
});
it("clears stale verification and keeps verified duplicates on registration", async () => {
  remember("verification", email, receipt);
  const Register = registration.options.component as () => React.ReactElement;
  const detail = "This email is already registered. Please log in or reset your password.";
  send({ detail, reason: "registered" }, 409);
  mount(<Register />);
  enter("Full name", "Ada");
  enter("Email", email.toUpperCase());
  enter("Password", "Sample-Test-972");
  enter("Confirm password", "Sample-Test-972");
  fireEvent.click(screen.getByText("Create account"));
  expect(await screen.findByRole("alert")).toHaveTextContent(detail);
  expect(screen.getByText("Forgot password?")).toHaveAttribute("href", "/forgot-password");
  expect(screen.getByText("Login")).toHaveAttribute("href", "/login");
  expect(navigate).not.toHaveBeenCalled();
  expect(sessionStorage.length).toBe(0);
});
it("starts password recovery without a stale challenge", () => {
  remember("reset", email, receipt);
  render(<ForgotPage />);
  expect(sessionStorage.length).toBe(0);
});
it("verifies with the replacement ID and normalized email", async () => {
  remember("verification", email.toUpperCase(), { ...receipt, resendIn: 0 });
  const post = send({ ...receipt, challenge: "replacement" }, 202);
  render(<VerifyPage flow="verification" />);
  await act(async () => {
    fireEvent.click(screen.getByText(/Resend OTP/));
  });
  post.mockResolvedValueOnce(Response.json({ verified: true }));
  fireEvent.paste(screen.getAllByRole("textbox")[0]!, {
    clipboardData: { getData: () => "012345" },
  });
  fireEvent.click(screen.getByText("Verify Email"));
  await waitFor(() => expect(navigate).toHaveBeenCalled());
  expect(JSON.parse(post.mock.calls[1]![1].body)).toEqual({
    email,
    challenge: "replacement",
    code: "012345",
  });
});
it("validates the address and sends recovery through the central service", async () => {
  const post = send(receipt, 202);
  render(<ForgotPage />);
  fireEvent.click(screen.getByText("Send OTP"));
  expect(screen.getByRole("alert")).toHaveTextContent("valid email");
  enter("Email address", email);
  fireEvent.click(screen.getByText("Send OTP"));
  expect(screen.getByRole("button")).toBeDisabled();
  await waitFor(() => expect(navigate).toHaveBeenCalledWith({ to: "/verify-reset-otp" }));
  expect(post.mock.calls[0]![0]).toMatch(/auth\/forgot-password\/$/);
});
it("supports typing, focus, backspace, arrows and complete paste with a leading zero", async () => {
  remember("verification", email, receipt);
  const post = send({ verified: true });
  render(<VerifyPage flow="verification" />);
  const inputs = screen.getAllByRole("textbox");
  expect(inputs).toHaveLength(6);
  fireEvent.change(inputs[0]!, { target: { value: "a" } });
  expect(inputs[0]).toHaveValue("");
  fireEvent.change(inputs[0]!, { target: { value: "7" } });
  expect(inputs[1]).toHaveFocus();
  fireEvent.keyDown(inputs[1]!, { key: "Backspace" });
  expect(inputs[0]).toHaveValue("");
  fireEvent.keyDown(inputs[0]!, { key: "ArrowRight" });
  expect(inputs[1]).toHaveFocus();
  fireEvent.paste(inputs[1]!, { clipboardData: { getData: () => "012345" } });
  expect(inputs.map((x) => (x as HTMLInputElement).value).join("")).toBe("012345");
  fireEvent.click(screen.getByText("Verify Email"));
  await waitFor(() =>
    expect(navigate).toHaveBeenCalledWith({ to: "/email-verified", replace: true }),
  );
  expect(JSON.parse(post.mock.calls[0]![1].body).code).toBe("012345");
});
it("expires input and enables resend according to server times", async () => {
  vi.useFakeTimers();
  remember("reset", email, { ...receipt, expiresIn: 2, resendIn: 1 });
  const post = send({ ...receipt, challenge: "next" });
  render(<VerifyPage flow="reset" />);
  const button = screen.getByText(/Resend OTP/);
  expect(button).toBeDisabled();
  act(() => vi.advanceTimersByTime(2100));
  expect(screen.getByText(/Code expired/)).toBeVisible();
  expect(button).toBeEnabled();
  await act(async () => {
    fireEvent.click(button);
  });
  expect(post.mock.calls[0]![0]).toMatch(/resend-reset-otp/);
  expect(screen.getByText("10:00")).toBeVisible();
});
it("handles delivery and network errors without showing server internals", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(Error("private trace")));
  render(<ForgotPage />);
  enter("Email address", email);
  fireEvent.click(screen.getByText("Send OTP"));
  expect(await screen.findByRole("alert")).toHaveTextContent("Network error");
  expect(screen.queryByText("private trace")).toBeNull();
});
it("keeps authorization in memory and clears it on reset", async () => {
  remember("reset", email, receipt);
  send({ authorization: "temporary-grant", expiresIn: 600 });
  const view = render(<VerifyPage flow="reset" />);
  fireEvent.paste(screen.getAllByRole("textbox")[0]!, {
    clipboardData: { getData: () => "012345" },
  });
  fireEvent.click(screen.getByText("Verify OTP"));
  await waitFor(() =>
    expect(navigate).toHaveBeenCalledWith({ to: "/reset-password", replace: true }),
  );
  expect(currentGrant()?.authorization).toBe("temporary-grant");
  expect(sessionStorage.length + localStorage.length).toBe(0);
  view.unmount();
  send({ changed: true });
  mount(<ResetPage />);
  const value = "Lake9-" + "a".repeat(100);
  enter("New Password", value);
  fireEvent.click(screen.getAllByLabelText("Show password")[0]!);
  expect(screen.getByLabelText("New Password")).toHaveAttribute("type", "text");
  enter("Confirm Password", "different");
  expect(screen.getByText("Reset Password")).toBeDisabled();
  enter("Confirm Password", value);
  fireEvent.click(screen.getByText("Reset Password"));
  await waitFor(() => expect(currentGrant()).toBeNull());
  expect(navigate).toHaveBeenCalledWith({ to: "/password-reset-success", replace: true });
});
it("links both success screens to login", () => {
  const page = render(<SuccessPage flow="reset" />);
  expect(screen.getByText("Continue to Login")).toHaveAttribute("href", "/login");
  page.rerender(<SuccessPage flow="verification" />);
  expect(screen.getByText("Email verified successfully!")).toBeVisible();
});
