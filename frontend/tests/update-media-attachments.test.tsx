// AI declaration: 50% or more AI-generated
// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import type { ReactNode } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { ProjectUpdate, UpdateMedia } from "@/api/models";
import { attachUpdateMedia, createProjectUpdate, deleteUpdateMedia, getUpdateMedia, updateProjectUpdate } from "@/api/updates";
import { completeUpload, createUpload, getUploadConfig } from "@/api/uploads";
import { CreateUpdateForm } from "@/components/projects/CreateUpdateForm";
import { EditUpdateForm } from "@/components/projects/EditUpdateForm";
import { UpdateMediaAttachmentsPane } from "@/components/projects/UpdateMediaAttachments";
import type { UploadConfig } from "@/lib/uploads/api-types";
import { uploadToR2 } from "@/lib/uploads/r2-upload";

const navigate = vi.hoisted(() => vi.fn());

vi.mock("@tanstack/react-router", () => ({
  Link: ({ children, to, search, ...props }: { children: ReactNode; to: string; search?: Record<string, string> }) => (
    <a href={`${to}?${new URLSearchParams(search)}`} {...props}>
      {children}
    </a>
  ),
  useNavigate: () => navigate,
}));

vi.mock("@/api/uploads", () => ({
  getUploadConfig: vi.fn(),
  createUpload: vi.fn(() => new Promise(() => {})),
  completeUpload: vi.fn(),
  getUpload: vi.fn(),
}));

vi.mock("@/api/updates", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/api/updates")>()),
  getAllProjectUpdates: vi.fn(async () => []),
  createProjectUpdate: vi.fn(),
  updateProjectUpdate: vi.fn(),
  getUpdateMedia: vi.fn(),
  attachUpdateMedia: vi.fn(),
  deleteUpdateMedia: vi.fn(),
}));

vi.mock("@/lib/uploads/r2-upload", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/uploads/r2-upload")>()),
  uploadToR2: vi.fn(() => ({ promise: Promise.resolve(), abort: vi.fn() })),
}));

const CONFIG: UploadConfig = {
  RESOURCE: {
    max_size: 1024 * 1024,
    allowed_mime: ["image/png", "application/pdf"],
    allowed_extensions: [".stl"],
  },
  PICTURE: {
    max_size: 1024 * 1024,
    allowed_mime: ["image/png"],
    allowed_extensions: [],
  },
  UPDATE_MEDIA: {
    max_size: 1024 * 1024,
    allowed_mime: ["image/png", "application/pdf"],
    allowed_extensions: [".stl", ".svg"],
  },
};

function makeMedia(overrides: Partial<UpdateMedia> = {}): UpdateMedia {
  return {
    id: "m1",
    update_id: "u1",
    filename: "prototype.png",
    mime_type: "image/png",
    size: 2048,
    created_at: "2026-11-15T12:00:00Z",
    ...overrides,
  };
}

const PROJECT = {
  id: "p1",
  title: "A cool project",
  summary: "A cool summary.",
  status: "DRAFT" as const,
};

function makeUpdate(overrides: Partial<ProjectUpdate> = {}): ProjectUpdate {
  return {
    id: "u1",
    project_id: "p1",
    author_id: "a1",
    title: "Base finished",
    body: "Finished the base.",
    type: "PROGRESS",
    public: true,
    created_at: "2026-05-14T12:00:00Z",
    updated_at: "2026-05-14T12:00:00Z",
    author: { username: "Anna Ji", profile_picture_link: null },
    media: [],
    ...overrides,
  };
}

function renderWithClient(ui: ReactNode) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const view = render(<QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>);
  return { ...view, queryClient };
}

const dropzone = () => screen.getByRole("button", { name: /drop files/i });

async function waitForEnabledDropzone() {
  await waitFor(() => expect(dropzone()).toHaveProperty("disabled", false));
}

function chooseFiles(container: HTMLElement, files: File[]) {
  const input = container.querySelector('input[type="file"]') as HTMLInputElement;
  fireEvent.change(input, { target: { files } });
}

function mockUploadSuccess(uploadId = "up-1", filename = "photo.png") {
  vi.mocked(createUpload).mockResolvedValue({
    upload_id: uploadId,
    url: "https://r2.example/signed",
    headers: { "Content-Type": "image/png" },
    expires_at: "2026-11-15T12:15:00Z",
  });
  vi.mocked(completeUpload).mockResolvedValue({
    upload_id: uploadId,
    kind: "UPDATE_MEDIA",
    filename,
    size: 4,
    status: "READY",
  });
}

beforeEach(() => {
  navigate.mockReset();
  vi.mocked(getUploadConfig).mockResolvedValue(CONFIG);
  vi.mocked(getUpdateMedia).mockResolvedValue([]);
  vi.mocked(attachUpdateMedia).mockResolvedValue(makeMedia());
  vi.mocked(deleteUpdateMedia).mockResolvedValue(undefined);
  vi.mocked(uploadToR2).mockReturnValue({ promise: Promise.resolve(), abort: vi.fn() });
  vi.spyOn(URL, "createObjectURL").mockImplementation((blob) => `blob:preview-${(blob as File).name}`);
  vi.spyOn(URL, "revokeObjectURL").mockImplementation(() => {});
});

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.clearAllMocks();
});

describe("UpdateMediaAttachmentsPane", () => {
  test("explains when upload rules cannot be loaded", async () => {
    vi.mocked(getUploadConfig).mockRejectedValue(new Error("down"));
    renderWithClient(<UpdateMediaAttachmentsPane projectId="p1" />);
    expect(await screen.findByText("Uploads are unavailable right now. Try again later.")).toBeTruthy();
    expect(dropzone()).toHaveProperty("disabled", true);
  });

  test("lists rejected files and starts uploading valid ones as UPDATE_MEDIA", async () => {
    const view = renderWithClient(<UpdateMediaAttachmentsPane projectId="p1" />);
    await waitForEnabledDropzone();

    chooseFiles(view.container, [
      new File(["data"], "Bracket.STL"),
      new File(["<svg/>"], "diagram.svg", { type: "image/svg+xml" }),
      new File(["bad"], "setup.exe"),
    ]);

    expect(screen.getByText("setup.exe isn't a supported file type.")).toBeTruthy();
    expect(createUpload).toHaveBeenCalledWith("UPDATE_MEDIA", expect.objectContaining({ name: "Bracket.STL" }));
    expect(createUpload).toHaveBeenCalledWith("UPDATE_MEDIA", expect.objectContaining({ name: "diagram.svg" }));
    expect(within(screen.getByRole("list", { name: "Attached files" })).getByText(/diagram\.svg/)).toBeTruthy();
  });

  test("in edit mode, shows existing media with delete buttons and stages new uploads without attaching immediately", async () => {
    const existing = makeMedia({ id: "m1", filename: "existing.png", size: 2048 });
    vi.mocked(getUpdateMedia).mockResolvedValue([existing]);
    mockUploadSuccess("up-2", "photo.png");
    const onUploadedIdsChange = vi.fn();

    const view = renderWithClient(
      <UpdateMediaAttachmentsPane
        projectId="p1"
        updateId="u1"
        initialMedia={[existing]}
        onUploadedIdsChange={onUploadedIdsChange}
      />,
    );
    await waitForEnabledDropzone();

    const list = screen.getByRole("list", { name: "Attached pictures" });
    expect(within(list).getByText("existing.png")).toBeTruthy();
    expect(within(list).getByRole("button", { name: "Delete existing.png" })).toBeTruthy();

    chooseFiles(view.container, [new File(["img"], "photo.png", { type: "image/png" })]);

    await waitFor(() => expect(onUploadedIdsChange).toHaveBeenCalledWith(["up-2"]));
    expect(attachUpdateMedia).not.toHaveBeenCalled();
    expect(within(screen.getByRole("list", { name: "Attached pictures" })).getByText("photo.png")).toBeTruthy();
    expect(screen.getByRole("img", { name: "photo.png" }).getAttribute("src")).toBe("blob:preview-photo.png");
  });

  test("confirms before staging deletion of a saved picture or file in edit mode", async () => {
    const picture = makeMedia({ id: "m1", filename: "existing.png", mime_type: "image/png", size: 2048 });
    const document = makeMedia({ id: "m2", filename: "spec.pdf", mime_type: "application/pdf", size: 4096 });
    vi.mocked(getUpdateMedia).mockResolvedValue([picture, document]);
    const onDeletedMediaIdsChange = vi.fn();

    renderWithClient(
      <UpdateMediaAttachmentsPane
        projectId="p1"
        updateId="u1"
        initialMedia={[picture, document]}
        onDeletedMediaIdsChange={onDeletedMediaIdsChange}
      />,
    );
    await waitForEnabledDropzone();

    // Cancel stages nothing.
    fireEvent.click(screen.getByRole("button", { name: "Delete existing.png" }));
    const picDialog = await screen.findByRole("dialog");
    expect(within(picDialog).getByRole("heading", { name: "Delete picture" })).toBeTruthy();
    fireEvent.click(within(picDialog).getByRole("button", { name: "Cancel" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(deleteUpdateMedia).not.toHaveBeenCalled();
    expect(onDeletedMediaIdsChange).toHaveBeenLastCalledWith([]);

    // Confirm stages deletion of the picture locally without calling the API.
    fireEvent.click(screen.getByRole("button", { name: "Delete existing.png" }));
    const confirmPicDialog = await screen.findByRole("dialog");
    fireEvent.click(within(confirmPicDialog).getByRole("button", { name: "Confirm" }));

    await waitFor(() => expect(screen.queryByText("existing.png")).toBeNull());
    expect(onDeletedMediaIdsChange).toHaveBeenLastCalledWith(["m1"]);
    expect(deleteUpdateMedia).not.toHaveBeenCalled();

    // Confirm stages deletion of the file locally.
    fireEvent.click(screen.getByRole("button", { name: "Delete spec.pdf" }));
    const fileDialog = await screen.findByRole("dialog");
    expect(within(fileDialog).getByRole("heading", { name: "Delete file" })).toBeTruthy();
    fireEvent.click(within(fileDialog).getByRole("button", { name: "Confirm" }));

    await waitFor(() => expect(screen.queryByText("spec.pdf")).toBeNull());
    expect(onDeletedMediaIdsChange).toHaveBeenLastCalledWith(["m1", "m2"]);
    expect(deleteUpdateMedia).not.toHaveBeenCalled();
  });

  test("removes a newly staged upload in edit mode without adding it to deletedMediaIds", async () => {
    const existing = makeMedia({ id: "m1", filename: "existing.png", mime_type: "image/png" });
    vi.mocked(getUpdateMedia).mockResolvedValue([existing]);
    mockUploadSuccess("up-88", "staged.png");
    const onUploadedIdsChange = vi.fn();
    const onDeletedMediaIdsChange = vi.fn();

    const view = renderWithClient(
      <UpdateMediaAttachmentsPane
        projectId="p1"
        updateId="u1"
        initialMedia={[existing]}
        onUploadedIdsChange={onUploadedIdsChange}
        onDeletedMediaIdsChange={onDeletedMediaIdsChange}
      />,
    );
    await waitForEnabledDropzone();

    chooseFiles(view.container, [new File(["img"], "staged.png", { type: "image/png" })]);
    await waitFor(() => expect(onUploadedIdsChange).toHaveBeenLastCalledWith(["up-88"]));

    fireEvent.click(screen.getByRole("button", { name: "Delete staged.png" }));
    const dialog = await screen.findByRole("dialog");
    fireEvent.click(within(dialog).getByRole("button", { name: "Confirm" }));

    await waitFor(() => expect(screen.queryByText("staged.png")).toBeNull());
    expect(onUploadedIdsChange).toHaveBeenLastCalledWith([]);
    expect(onDeletedMediaIdsChange).toHaveBeenLastCalledWith([]);
    expect(deleteUpdateMedia).not.toHaveBeenCalled();
  });

  test("deletes staged media in create mode after confirmation without calling deleteUpdateMedia", async () => {
    mockUploadSuccess("up-77", "photo.png");
    const onUploadedIdsChange = vi.fn();

    const view = renderWithClient(
      <UpdateMediaAttachmentsPane projectId="p1" onUploadedIdsChange={onUploadedIdsChange} />,
    );
    await waitForEnabledDropzone();

    chooseFiles(view.container, [new File(["img"], "photo.png", { type: "image/png" })]);

    await waitFor(() => expect(onUploadedIdsChange).toHaveBeenLastCalledWith(["up-77"]));

    fireEvent.click(screen.getByRole("button", { name: "Delete photo.png" }));
    const dialog = await screen.findByRole("dialog");
    fireEvent.click(within(dialog).getByRole("button", { name: "Confirm" }));

    await waitFor(() => expect(screen.queryByText("photo.png")).toBeNull());
    expect(onUploadedIdsChange).toHaveBeenLastCalledWith([]);
    expect(deleteUpdateMedia).not.toHaveBeenCalled();
  });
});

describe("CreateUpdateForm media attachments", () => {
  test("disables posting while uploading and submits media_upload_ids once ready", async () => {
    let resolveR2!: () => void;
    vi.mocked(uploadToR2).mockReturnValue({
      promise: new Promise<void>((resolve) => {
        resolveR2 = resolve;
      }),
      abort: vi.fn(),
    });
    mockUploadSuccess("up-42", "photo.png");
    vi.mocked(createProjectUpdate).mockResolvedValue(makeUpdate());

    const view = renderWithClient(<CreateUpdateForm projectId="p1" />);
    await waitForEnabledDropzone();

    fireEvent.change(screen.getByLabelText(/Update title/), { target: { value: "Added photos" } });
    fireEvent.change(screen.getByLabelText(/Detailed content/), { target: { value: "Here is the build." } });
    fireEvent.click(screen.getByRole("radio", { name: "Progress" }));

    chooseFiles(view.container, [new File(["img"], "photo.png", { type: "image/png" })]);

    const postButton = screen.getByRole("button", { name: /Post update/i });
    await waitFor(() => expect(postButton).toHaveProperty("disabled", true));
    expect(screen.getByRole("progressbar", { name: "photo.png upload progress" })).toBeTruthy();
    expect(screen.getByRole("img", { name: "photo.png" }).getAttribute("src")).toBe("blob:preview-photo.png");

    resolveR2();

    await waitFor(() => expect(postButton).toHaveProperty("disabled", false));
    expect(within(screen.getByRole("list", { name: "Attached pictures" })).getByText("photo.png")).toBeTruthy();
    expect(screen.getByRole("img", { name: "photo.png" }).getAttribute("src")).toBe("blob:preview-photo.png");

    fireEvent.click(postButton);

    await waitFor(() =>
      expect(createProjectUpdate).toHaveBeenCalledWith("p1", {
        title: "Added photos",
        body: "Here is the build.",
        type: "PROGRESS",
        references: [],
        media_upload_ids: ["up-42"],
      }),
    );
  });
});

describe("EditUpdateForm media attachments", () => {
  test("guards both Save buttons while uploading, enables saving for media-only changes, and saves via PATCH", async () => {
    let resolveR2!: () => void;
    vi.mocked(uploadToR2).mockReturnValue({
      promise: new Promise<void>((resolve) => {
        resolveR2 = resolve;
      }),
      abort: vi.fn(),
    });
    mockUploadSuccess("up-99", "photo.png");

    const savedMedia = makeMedia({ id: "m1", filename: "saved.pdf", mime_type: "application/pdf" });
    const addedMedia = makeMedia({ id: "m2", filename: "photo.png", mime_type: "image/png", size: 3 });
    vi.mocked(getUpdateMedia).mockResolvedValueOnce([savedMedia]).mockResolvedValue([savedMedia, addedMedia]);
    vi.mocked(updateProjectUpdate).mockResolvedValue(makeUpdate({ media: [savedMedia, addedMedia] }));

    const view = renderWithClient(
      <EditUpdateForm
        project={PROJECT}
        update={makeUpdate({ media: [savedMedia] })}
      />,
    );
    await waitForEnabledDropzone();

    expect(screen.getByRole("heading", { name: "Attachments" })).toBeTruthy();
    expect(screen.getByRole("region", { name: "Attached pictures" })).toBeTruthy();
    expect(screen.getByRole("region", { name: "Attached files" })).toBeTruthy();
    expect(within(screen.getByRole("list", { name: "Attached files" })).getByText("saved.pdf")).toBeTruthy();
    expect(screen.getByText("PDF")).toBeTruthy();

    const saveAndClose = screen.getByRole("button", { name: "Save & close" });
    const saveChanges = screen.getByRole("button", { name: "Save changes" });
    expect(saveAndClose).toHaveProperty("disabled", true);
    expect(saveChanges).toHaveProperty("disabled", true);

    chooseFiles(view.container, [new File(["img"], "photo.png", { type: "image/png" })]);
    await waitFor(() => expect(screen.getByRole("progressbar", { name: "photo.png upload progress" })).toBeTruthy());
    expect(saveAndClose).toHaveProperty("disabled", true);
    expect(saveChanges).toHaveProperty("disabled", true);

    resolveR2();

    await waitFor(() => expect(saveChanges).toHaveProperty("disabled", false));
    expect(saveAndClose).toHaveProperty("disabled", false);
    expect(attachUpdateMedia).not.toHaveBeenCalled();

    fireEvent.click(saveChanges);

    await waitFor(() =>
      expect(updateProjectUpdate).toHaveBeenCalledWith("p1", "u1", {
        media_upload_ids: ["up-99"],
      }),
    );
    expect(await screen.findByRole("status")).toBeTruthy();
    expect(saveChanges).toHaveProperty("disabled", true);
    expect(saveAndClose).toHaveProperty("disabled", true);
    const pictures = within(screen.getByRole("list", { name: "Attached pictures" })).getAllByText("photo.png");
    expect(pictures).toHaveLength(1);
    expect(screen.getByRole("img", { name: "photo.png" }).getAttribute("src")).toBe("blob:preview-photo.png");
  });

  test("Cancel after uploading leaves without saving or attaching media", async () => {
    mockUploadSuccess("up-55", "discarded.png");
    vi.mocked(getUpdateMedia).mockResolvedValue([]);

    const view = renderWithClient(
      <EditUpdateForm project={PROJECT} update={makeUpdate()} />,
    );
    await waitForEnabledDropzone();

    chooseFiles(view.container, [new File(["img"], "discarded.png", { type: "image/png" })]);
    await waitFor(() => expect(screen.getByRole("button", { name: "Save changes" })).toHaveProperty("disabled", false));

    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));

    expect(updateProjectUpdate).not.toHaveBeenCalled();
    expect(attachUpdateMedia).not.toHaveBeenCalled();
    expect(navigate).toHaveBeenCalledWith({ to: "/view-project", search: { projectId: "p1" } });
  });

  test("stages deletion and replacement in EditUpdateForm and submits both on Save", async () => {
    const oldPic = makeMedia({ id: "m1", filename: "old.png", mime_type: "image/png" });
    const newPic = makeMedia({ id: "m2", filename: "replacement.png", mime_type: "image/png", size: 3 });
    mockUploadSuccess("up-101", "replacement.png");
    vi.mocked(getUpdateMedia).mockResolvedValueOnce([oldPic]).mockResolvedValue([newPic]);
    vi.mocked(updateProjectUpdate).mockResolvedValue(makeUpdate({ media: [newPic] }));

    const view = renderWithClient(
      <EditUpdateForm project={PROJECT} update={makeUpdate({ media: [oldPic] })} />,
    );
    await waitForEnabledDropzone();

    const saveChanges = screen.getByRole("button", { name: "Save changes" });
    expect(saveChanges).toHaveProperty("disabled", true);

    // Stage deletion of old.png.
    fireEvent.click(screen.getByRole("button", { name: "Delete old.png" }));
    const dialog = await screen.findByRole("dialog");
    fireEvent.click(within(dialog).getByRole("button", { name: "Confirm" }));

    await waitFor(() => expect(screen.queryByText("old.png")).toBeNull());
    expect(saveChanges).toHaveProperty("disabled", false);
    expect(deleteUpdateMedia).not.toHaveBeenCalled();

    // Stage upload of replacement.png and wait until upload finishes.
    chooseFiles(view.container, [new File(["img"], "replacement.png", { type: "image/png" })]);
    await waitFor(() => expect(screen.getByRole("button", { name: "Delete replacement.png" })).toBeTruthy());
    await waitFor(() => expect(saveChanges).toHaveProperty("disabled", false));

    fireEvent.click(saveChanges);

    await waitFor(() =>
      expect(updateProjectUpdate).toHaveBeenCalledWith("p1", "u1", {
        deleted_media_ids: ["m1"],
        media_upload_ids: ["up-101"],
      }),
    );
    expect(await screen.findByRole("status")).toBeTruthy();
    expect(saveChanges).toHaveProperty("disabled", true);
    expect(screen.getByRole("img", { name: "replacement.png" }).getAttribute("src")).toBe("blob:preview-replacement.png");
  });

  test("Cancel after staging deletion leaves without calling PATCH or DELETE", async () => {
    const oldPic = makeMedia({ id: "m1", filename: "old.png", mime_type: "image/png" });
    vi.mocked(getUpdateMedia).mockResolvedValue([oldPic]);

    renderWithClient(
      <EditUpdateForm project={PROJECT} update={makeUpdate({ media: [oldPic] })} />,
    );
    await waitForEnabledDropzone();

    fireEvent.click(screen.getByRole("button", { name: "Delete old.png" }));
    const dialog = await screen.findByRole("dialog");
    fireEvent.click(within(dialog).getByRole("button", { name: "Confirm" }));

    await waitFor(() => expect(screen.queryByText("old.png")).toBeNull());
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));

    expect(updateProjectUpdate).not.toHaveBeenCalled();
    expect(deleteUpdateMedia).not.toHaveBeenCalled();
    expect(navigate).toHaveBeenCalledWith({ to: "/view-project", search: { projectId: "p1" } });
  });
});
