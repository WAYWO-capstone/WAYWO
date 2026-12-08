// AI declaration: Below 50% AI-generated
import { useEffect, useState } from "react";
import { Button } from "../ui/Button";
import { Pencil, ImagePlus, Trash } from "lucide-react";
import Cropper, { type Area, type Point } from "react-easy-crop";
import { UploadDropzone } from "@/components/uploads/UploadDropzone";
import { UploadRow } from "@/components/uploads/UploadRow";
import {
  removeProjectBanner,
  updateProjectBanner,
} from "@/api/project-banners";
import type { ProjectBanner as ProjectBannerData } from "@/api/models";
import { acceptFor, validateFile } from "@/lib/uploads/validate";
import { useUploadConfig } from "@/lib/uploads/use-upload-config";
import { useUploadManager } from "@/lib/uploads/use-upload-manager";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "../ui/Dialog";

const DEFAULT_ASPECT_RATIO = 7 / 1;

const MAX_IMAGE_PIXELS = 25_000_000;
const MAX_BANNER_SIDE = 2400;

export default function BannerEditor({
  projectId,
  banner,
  onBannerChange,
}: {
  projectId: string;
  banner: ProjectBannerData | null;
  onBannerChange: (banner: ProjectBannerData | null) => void;
}) {
  const config = useUploadConfig();
  const uploads = useUploadManager({
    onUploaded: async (item) => {
      if (!item.uploadId) {
        throw new Error("Could not save the project banner. Try again.");
      }
      const saved = await updateProjectBanner(projectId, item.uploadId);
      onBannerChange(saved);
    },
  });
  const activeUploads = uploads.items.filter((item) => item.status !== "done");
  const uploadRules = config.data?.PROJECT_BANNER;
  const uploadError = config.isError
    ? "Uploads are unavailable right now."
    : null;
  const isUploading = uploads.isBusy;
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
      uploads.add("PROJECT_BANNER", [croppedFile]);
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
      await removeProjectBanner(projectId);
      onBannerChange(null);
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
    <div className="space-y-2">
      <Dialog open={isOpen} onOpenChange={setIsOpen}>
        <DialogTrigger
          render={
            <Button
              type="button"
              variant="secondary"
              disabled={isUploading}
              className="mb-2"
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
      {activeUploads.length > 0 && (
        <ul aria-label="Banner uploads in progress" className="space-y-2">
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
