// AI declaration: Below 50% AI-generated
import type { ProjectBanner as ProjectBannerData } from "@/api/models";
import { cn } from "cn";

export default function ProjectBanner({
  banner,
}: {
  banner?: ProjectBannerData | null;
}) {
  return (
    <div
      className={cn(
        "relative flex h-20 items-center justify-center",
        !!banner && "h-36 sm:h-80",
      )}
    >
      {banner && (
        <img
          src={banner.image_url}
          alt="Project banner image"
          className="absolute inset-0 size-full object-cover"
        />
      )}
    </div>
  );
}
