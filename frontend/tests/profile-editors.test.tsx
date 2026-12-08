// AI declaration: 50% or more AI-generated
// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import type { ReactNode } from "react";
import { afterEach, describe, expect, test } from "vitest";
import { BioEditor } from "@/components/profile/BioEditor";
import { EmailEditor } from "@/components/profile/EmailEditor";

function renderWithQueries(ui: ReactNode) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(<QueryClientProvider client={client}>{ui}</QueryClientProvider>);
}

afterEach(cleanup);

describe("email editor", () => {
  test("clicking the email opens the editor", () => {
    renderWithQueries(<EmailEditor email="anna@example.com" />);
    const field = screen.getByLabelText("Email") as HTMLInputElement;
    expect(field.readOnly).toBe(true);
    expect(screen.queryByLabelText("Password")).toBeNull();

    fireEvent.click(field);

    expect(field.readOnly).toBe(false);
    expect(screen.getByLabelText("Password")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Edit email" })).toBeNull();
  });

  test("the pencil still opens the editor", () => {
    renderWithQueries(<EmailEditor email="anna@example.com" />);
    fireEvent.click(screen.getByRole("button", { name: "Edit email" }));
    expect((screen.getByLabelText("Email") as HTMLInputElement).readOnly).toBe(false);
  });

  test("Cancel closes the editor and keeps the saved email", () => {
    renderWithQueries(<EmailEditor email="anna@example.com" />);
    const field = screen.getByLabelText("Email") as HTMLInputElement;
    fireEvent.click(field);
    fireEvent.change(field, { target: { value: "new@example.com" } });
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));

    expect(field.readOnly).toBe(true);
    expect(field.value).toBe("anna@example.com");
  });
});

describe("bio editor", () => {
  test("clicking the bio opens the editor", () => {
    renderWithQueries(<BioEditor bio="I build things." />);
    const field = screen.getByLabelText("About me") as HTMLTextAreaElement;
    expect(field.readOnly).toBe(true);

    fireEvent.click(field);

    expect(field.readOnly).toBe(false);
    expect(screen.getByRole("button", { name: "Save" })).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Edit about me" })).toBeNull();
  });

  test("clicking an empty bio also opens the editor", () => {
    renderWithQueries(<BioEditor bio={null} />);
    const field = screen.getByLabelText("About me") as HTMLTextAreaElement;
    fireEvent.click(field);
    expect(field.readOnly).toBe(false);
  });

  test("the pencil still opens the editor", () => {
    renderWithQueries(<BioEditor bio="I build things." />);
    fireEvent.click(screen.getByRole("button", { name: "Edit about me" }));
    expect((screen.getByLabelText("About me") as HTMLTextAreaElement).readOnly).toBe(false);
  });
});
