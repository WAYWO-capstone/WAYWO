import { useEffect, useState } from "react";
import { Button } from "../ui/button";
import { Pencil, ImagePlus, Trash } from "lucide-react";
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
  removeProjectBanner,
  updateProjectBanner,
} from "@/api/project-banners";
import type { ProjectBanner as ProjectBannerData } from "@/api/models";
import { useUploadConfig } from "@/lib/uploads/use-upload-config";
import type { UploadKindConfig } from "@/lib/uploads/api-types";
import { useUploadManager } from "@/lib/uploads/use-upload-manager";
import { acceptFor, validateFile } from "@/lib/uploads/validate";
import { cn } from "cn";

const MAX_IMAGE_PIXELS = 25_000_000;
const MAX_BANNER_SIDE = 2400;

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
  const [banner, setBanner] = useState(initialBanner);
  const config = useUploadConfig();
  const uploads = useUploadManager({
    onUploaded: async (item) => {
      if (!projectId || !item.uploadId) {
        throw new Error("Could not save the project banner. Try again.");
      }
      const saved = await updateProjectBanner(projectId, item.uploadId);
      setBanner(saved);
    },
  });

  const activeUploads = uploads.items.filter((item) => item.status !== "done");
  const uploadRules = config.data?.PROJECT_BANNER;

  function saveBanner(croppedFile: File) {
    if (!projectId) return;
    uploads.add("PROJECT_BANNER", [croppedFile]);
  }

  async function removeBanner() {
    if (!projectId) return;
    await removeProjectBanner(projectId);
    setBanner(null);
  }

  return (
    <div
      className={cn(
        "group h-20 relative flex items-center justify-center",
        !!banner && "h-36 sm:h-80",
      )}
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
          isUploading={uploads.isBusy}
          uploadRules={uploadRules}
          uploadError={
            config.isError ? "Uploads are unavailable right now." : null
          }
          onConfirm={saveBanner}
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
  isUploading,
  uploadRules,
  uploadError,
  onConfirm,
  onRemove,
}: {
  banner: ProjectBannerData | null;
  isUploading: boolean;
  uploadRules: UploadKindConfig | undefined;
  uploadError: string | null;
  onConfirm: (file: File) => void;
  onRemove: () => Promise<void>;
}) {
  const DEFAULT_ASPECT_RATIO = 7 / 1;
  const [aspectRatio, setAspectRatio] = useState(DEFAULT_ASPECT_RATIO);
  const [crop, setCrop] = useState<Point>({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [localImageUrl, setLocalImageUrl] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [croppedAreaPixels, setCroppedAreaPixels] = useState<Area | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);
  const [isOpen, setIsOpen] = useState(false);
  const [isConfirming, setIsConfirming] = useState(false);
  const [isCheckingImage, setIsCheckingImage] = useState(false);
  const [cropError, setCropError] = useState<string | null>(null);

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
      setLocalImageUrl(imageUrl);
      setCrop({ x: 0, y: 0 });
      setZoom(1);
      setCroppedAreaPixels(null);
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
      !localImageUrl ||
      !selectedFile ||
      !croppedAreaPixels ||
      isUploading ||
      isCheckingImage
    )
      return;

    setIsConfirming(true);
    setCropError(null);
    try {
      const croppedFile = await cropImageToFile(
        localImageUrl,
        croppedAreaPixels,
        selectedFile.name,
      );
      if (uploadRules) {
        const validationError = validateFile(croppedFile, uploadRules);
        if (validationError) {
          setCropError(validationError);
          return;
        }
      }
      onConfirm(croppedFile);
      setSelectedFile(null);
      setLocalImageUrl(null);
      setCroppedAreaPixels(null);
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
      setCroppedAreaPixels(null);
      setIsOpen(false);
    } catch (error) {
      setCropError(
        error instanceof Error ? error.message : "Could not remove the banner.",
      );
    } finally {
      setIsConfirming(false);
    }
  }

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger
        render={
          <Button
            type="button"
            variant="secondary"
            disabled={isUploading}
            className={cn(
              "absolute top-3 right-4 drop-shadow-sm transition-opacity opacity-100 sm:opacity-0 sm:group-hover:opacity-100 sm:focus-visible:opacity-100",
              !banner && "sm:opacity-100",
            )}
          />
        }
      >
        {banner ? (
          <>
            <Pencil /> Edit banner
          </>
        ) : (
          <>

            <ImagePlus /> Add a banner image
          </>
        )}
      </DialogTrigger>
      <DialogContent className="w-[600px] max-w-full">
        <DialogHeader>
          <DialogTitle>Edit project banner</DialogTitle>
        </DialogHeader>
        <div className="relative h-56 w-full overflow-hidden rounded-md bg-muted sm:h-72">
          {isCheckingImage ? (
            <p className="flex h-full items-center justify-center px-4 text-center text-sm text-muted-foreground">
              Checking image dimensions...
            </p>
          ) : localImageUrl ? (
            <Cropper
              key={localImageUrl}
              image={localImageUrl}
              crop={crop}
              zoom={zoom}
              aspect={aspectRatio}
              onCropChange={setCrop}
              onZoomChange={setZoom}
              showGrid={false}
              onCropComplete={(_, pixels) => setCroppedAreaPixels(pixels)}
            />
          ) : (
            <p className="flex h-full items-center justify-center px-4 text-center text-sm text-muted-foreground">
              Upload an image to preview and crop your banner.
            </p>
          )}
        </div>

        <UploadDropzone
          onFiles={handleFiles}
          label={localImageUrl || banner ? "Change banner" : "Upload banner"}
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
              !localImageUrl ||
              !croppedAreaPixels ||
              isConfirming ||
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
              disabled={isConfirming || isUploading || isCheckingImage}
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

async function cropImageToFile(
  source: string,
  area: Area,
  originalName: string,
): Promise<File> {
  const image = new Image();
  image.src = source;
  try {
    await image.decode();
  } catch {
    throw new Error("Could not read this image. Choose a valid image file.");
  }

  const width = Math.max(1, Math.round(area.width));
  const height = Math.max(1, Math.round(area.height));
  const scale = Math.min(1, MAX_BANNER_SIDE / Math.max(width, height));
  const targetWidth = Math.max(1, Math.round(width * scale));
  const targetHeight = Math.max(1, Math.round(height * scale));

  const canvas = document.createElement("canvas");
  canvas.width = targetWidth;
  canvas.height = targetHeight;
  const context = canvas.getContext("2d");
  if (!context) {
    throw new Error("Could not crop this image in your browser.");
  }
  context.drawImage(
    image,
    area.x,
    area.y,
    area.width,
    area.height,
    0,
    0,
    targetWidth,
    targetHeight,
  );

  const blob =
    (await canvasToBlob(canvas, "image/webp", 0.9)) ??
    (await canvasToBlob(canvas, "image/png"));
  if (!blob) {
    throw new Error("Could not encode the cropped banner image.");
  }

  const extension = blob.type === "image/webp" ? ".webp" : ".png";
  const baseName = originalName.replace(/\.[^.]+$/, "") || "banner";
  return new File([blob], `${baseName}${extension}`, { type: blob.type });
}

function canvasToBlob(
  canvas: HTMLCanvasElement,
  type: string,
  quality?: number,
): Promise<Blob | null> {
  return new Promise((resolve) => {
    canvas.toBlob((blob) => resolve(blob), type, quality);
  });
}
