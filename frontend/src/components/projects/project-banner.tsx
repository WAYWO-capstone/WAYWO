import { useEffect, useRef, useState } from "react";
import { Button } from "../ui/button";
import { Pencil, Plus, Trash } from "lucide-react";
import Cropper, { type Area, type Point } from "react-easy-crop";
import { UploadDropzone } from "@/components/uploads/upload-dropzone";
import { UploadRow } from "@/components/uploads/upload-row";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "../ui/dialog";
import {
  getProjectBanner,
  removeProjectBanner,
  updateProjectBanner,
} from "@/api/project-banners";
import type {
  ProjectBanner as ProjectBannerData,
  ProjectBannerCrop,
} from "@/api/models";
import { useUploadConfig } from "@/lib/uploads/use-upload-config";
import type { UploadKindConfig } from "@/lib/uploads/api-types";
import { useUploadManager } from "@/lib/uploads/use-upload-manager";
import { acceptFor, validateFile } from "@/lib/uploads/validate";
import { cn } from "cn";

const MAX_IMAGE_PIXELS = 25_000_000;

export type ProjectBannerProps = {
  projectId?: string;
  banner?: ProjectBannerData | null;
  canManage?: boolean;
};

export default function ProjectBanner({
  projectId,
  banner: initialBanner = null,
  canManage = false,
}: ProjectBannerProps) {
  const [isHoveringBanner, setIsHoveringBanner] = useState(false);
  const [banner, setBanner] = useState(initialBanner);
  const pendingCrop = useRef<ProjectBannerCrop | null>(null);
  const config = useUploadConfig();
  const uploads = useUploadManager({
    onUploaded: async (item) => {
      if (!projectId || !item.uploadId || !pendingCrop.current) {
        throw new Error("Could not save the project banner. Try again.");
      }
      const saved = await updateProjectBanner(
        projectId,
        pendingCrop.current,
        item.uploadId,
      );
      setBanner(saved);
      pendingCrop.current = null;
    },
  });

  const activeUploads = uploads.items.filter((item) => item.status !== "done");
  const uploadRules = config.data?.PROJECT_BANNER;

  async function saveCrop(file: File | null, cropArea: ProjectBannerCrop) {
    if (!projectId) return;
    if (file) {
      pendingCrop.current = cropArea;
      uploads.add("PROJECT_BANNER", [file]);
      return;
    }

    setBanner(await updateProjectBanner(projectId, cropArea));
  }

  async function removeBanner() {
    if (!projectId) return;
    await removeProjectBanner(projectId);
    setBanner(null);
  }

  return (
    <div
      className={cn(
        "h-20 relative flex items-center justify-center",
        !!banner && "h-36 sm:h-80",
      )}
      onMouseEnter={() => setIsHoveringBanner(true)}
      onMouseLeave={() => setIsHoveringBanner(false)}
    >
      {banner && (
        <img
          src={banner.image_url}
          alt=""
          className="absolute inset-0 size-full object-cover"
        />
      )}
      {canManage && projectId && (
        <BannerEditor
          banner={banner}
          isVisible={isHoveringBanner}
          isUploading={uploads.isBusy}
          uploadRules={uploadRules}
          uploadError={
            config.isError ? "Uploads are unavailable right now." : null
          }
          onLoadSource={() => getProjectBanner(projectId)}
          onConfirm={saveCrop}
          onRemove={removeBanner}
        />
      )}
      {activeUploads.length > 0 && (
        <ul
          aria-label="Banner uploads in progress"
          className="absolute right-4 bottom-3 left-4 z-10 space-y-2 sm:left-auto sm:w-96"
        >
          {activeUploads.map((item) => (
            <UploadRow
              key={item.id}
              item={item}
              onRetry={uploads.retry}
              onRemove={uploads.remove}
            />
          ))}
        </ul>
      )}
    </div>
  );
}

function BannerEditor({
  banner,
  isVisible,
  isUploading,
  uploadRules,
  uploadError,
  onLoadSource,
  onConfirm,
  onRemove,
}: {
  banner: ProjectBannerData | null;
  isVisible: boolean;
  isUploading: boolean;
  uploadRules: UploadKindConfig | undefined;
  uploadError: string | null;
  onLoadSource: () => Promise<ProjectBannerData>;
  onConfirm: (file: File | null, crop: ProjectBannerCrop) => Promise<void>;
  onRemove: () => Promise<void>;
}) {
  const DEFAULT_ASPECT_RATIO = 7 / 1;
  const [aspectRatio, setAspectRatio] = useState(DEFAULT_ASPECT_RATIO);
  const [crop, setCrop] = useState<Point>({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [localImageUrl, setLocalImageUrl] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loadedBanner, setLoadedBanner] = useState<ProjectBannerData | null>(
    null,
  );
  const [croppedArea, setCroppedArea] = useState<Area | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);
  const [isOpen, setIsOpen] = useState(false);
  const [isConfirming, setIsConfirming] = useState(false);
  const [isLoadingSource, setIsLoadingSource] = useState(false);
  const [isCheckingImage, setIsCheckingImage] = useState(false);
  const [cropError, setCropError] = useState<string | null>(null);
  const editorBanner = loadedBanner ?? banner;
  const sourceUrl = localImageUrl ?? editorBanner?.source_url ?? null;

  useEffect(() => {
    const getVariableAspectRatio = () => {
      const bannerHeight = window.innerWidth >= 640 ? 320 : 144;
      return window.innerWidth / bannerHeight;
    };
    const updateAspectRatio = () => setAspectRatio(getVariableAspectRatio());

    updateAspectRatio();
    window.addEventListener("resize", updateAspectRatio);
    return () => window.removeEventListener("resize", updateAspectRatio);
  }, []);

  useEffect(() => {
    if (!localImageUrl) return;
    return () => URL.revokeObjectURL(localImageUrl);
  }, [localImageUrl]);

  async function handleFiles(files: File[]) {
    const file = files[0];
    if (!file) return;
    const validationError = uploadRules
      ? validateFile(file, uploadRules)
      : (uploadError ?? "Uploads are unavailable right now.");
    if (validationError) {
      setFileError(validationError);
      return;
    }

    setFileError(null);
    setIsCheckingImage(true);
    const imageUrl = URL.createObjectURL(file);
    try {
      await checkImagePixelLimit(imageUrl);
      setSelectedFile(file);
      setLoadedBanner(null);
      setLocalImageUrl(imageUrl);
      setCrop({ x: 0, y: 0 });
      setZoom(1);
      setCroppedArea(null);
      setCropError(null);
    } catch (error) {
      URL.revokeObjectURL(imageUrl);
      setFileError(
        error instanceof Error ? error.message : "Could not read this image.",
      );
    } finally {
      setIsCheckingImage(false);
    }
  }

  async function handleConfirm() {
    if (
      !sourceUrl ||
      !croppedArea ||
      isUploading ||
      isLoadingSource ||
      isCheckingImage
    )
      return;

    setIsConfirming(true);
    setCropError(null);
    try {
      await onConfirm(selectedFile, {
        x: croppedArea.x,
        y: croppedArea.y,
        width: croppedArea.width,
        height: croppedArea.height,
      });
      if (selectedFile) {
        setSelectedFile(null);
        setLocalImageUrl(null);
        setLoadedBanner(null);
      }
      setIsOpen(false);
    } catch (error) {
      setCropError(
        error instanceof Error ? error.message : "Could not save the banner.",
      );
    } finally {
      setIsConfirming(false);
    }
  }

  async function handleRemove() {
    setIsConfirming(true);
    setCropError(null);
    try {
      await onRemove();
      setSelectedFile(null);
      setLocalImageUrl(null);
      setLoadedBanner(null);
      setIsOpen(false);
    } catch (error) {
      setCropError(
        error instanceof Error ? error.message : "Could not remove the banner.",
      );
    } finally {
      setIsConfirming(false);
    }
  }

  async function handleOpenChange(open: boolean) {
    setIsOpen(open);
    if (!open || !banner || selectedFile) return;

    setIsLoadingSource(true);
    setCropError(null);
    setCroppedArea(null);
    try {
      const current = await onLoadSource();
      if (!current.source_url) {
        throw new Error("Could not load the original banner image.");
      }
      await checkImagePixelLimit(current.source_url);
      setLoadedBanner(current);
    } catch (error) {
      setCropError(
        error instanceof Error
          ? error.message
          : "Could not load the original banner image.",
      );
    } finally {
      setIsLoadingSource(false);
    }
  }

  const initialCroppedArea = localImageUrl
    ? undefined
    : editorBanner?.crop_area;

  return (
    <Dialog open={isOpen} onOpenChange={(open) => void handleOpenChange(open)}>
      <DialogTrigger
        render={
          <Button
            type="button"
            variant="secondary"
            disabled={isUploading}
            className={`absolute top-3 right-4 drop-shadow-sm transition-opacity ${
              isVisible
                ? "opacity-100"
                : "pointer-events-none opacity-0 focus-visible:pointer-events-auto focus-visible:opacity-100"
            }`}
          />
        }
      >
        {banner ? (
          <>
            <Pencil /> Edit
          </>
        ) : (
          <>
            <Plus /> Add a banner image
          </>
        )}
      </DialogTrigger>
      <DialogContent className="w-[600px] max-w-full">
        <DialogHeader>
          <DialogTitle>Edit project banner</DialogTitle>
        </DialogHeader>
        <div className="relative h-56 w-full overflow-hidden rounded-md bg-muted sm:h-72">
          {isLoadingSource || isCheckingImage ? (
            <p className="flex h-full items-center justify-center px-4 text-center text-sm text-muted-foreground">
              {isCheckingImage
                ? "Checking image dimensions..."
                : "Loading original banner..."}
            </p>
          ) : sourceUrl ? (
            <Cropper
              key={sourceUrl}
              image={sourceUrl}
              crop={crop}
              zoom={zoom}
              aspect={aspectRatio}
              onCropChange={setCrop}
              onZoomChange={setZoom}
              showGrid={false}
              initialCroppedAreaPercentages={initialCroppedArea}
              onCropComplete={(area) => setCroppedArea(area)}
            />
          ) : (
            <p className="flex h-full items-center justify-center px-4 text-center text-sm text-muted-foreground">
              Upload an image to preview and crop your banner.
            </p>
          )}
        </div>

        <UploadDropzone
          onFiles={handleFiles}
          label={sourceUrl ? "Change banner" : "Upload banner"}
          accept={uploadRules ? acceptFor(uploadRules) : "image/*"}
          multiple={false}
          disabled={!uploadRules || isUploading || isCheckingImage}
          busy={!uploadRules && !uploadError}
          errors={[
            ...(fileError ? [fileError] : []),
            ...(uploadError ? [uploadError] : []),
          ]}
        />
        {cropError && (
          <p role="alert" className="text-sm text-destructive">
            {cropError}
          </p>
        )}
        <div className="flex justify-end flex-col gap-2">
          <Button
            type="button"
            size={"lg"}
            className={"w-full"}
            disabled={
              !sourceUrl ||
              !croppedArea ||
              isConfirming ||
              isLoadingSource ||
              isCheckingImage ||
              isUploading
            }
            onClick={() => void handleConfirm()}
          >
            {isConfirming ? "Saving..." : "Confirm"}
          </Button>
          {banner && (
            <Button
              type="button"
              variant="destructive"
              className={"w-full"}
              disabled={
                isConfirming ||
                isUploading ||
                isLoadingSource ||
                isCheckingImage
              }
              onClick={() => void handleRemove()}
            >
              <Trash /> Remove banner
            </Button>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}

async function checkImagePixelLimit(source: string): Promise<void> {
  const image = new Image();
  image.src = source;
  try {
    await image.decode();
  } catch {
    throw new Error("Could not read this image. Choose a valid image file.");
  }

  if (image.naturalWidth * image.naturalHeight > MAX_IMAGE_PIXELS) {
    throw new Error("Images must be 25 megapixels or smaller.");
  }
}
