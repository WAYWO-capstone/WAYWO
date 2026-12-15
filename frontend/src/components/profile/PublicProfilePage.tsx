// AI declaration: Below 50% AI-generated
import { Link } from "@tanstack/react-router";
import { LoaderCircle } from "lucide-react";
import type { ReactNode } from "react";
import { ProfileAvatar } from "@/components/profile/ProfileAvatar";
import { ProfileProjects, type ProfileProject } from "@/components/profile/ProfileProjects";
import { Button } from "@/components/ui/Button";
import { useCurrentProfile } from "@/lib/auth";
import { cn } from "@/lib/utils";

export interface CreatorProfile {
  username: string;
  bio: string | null;
  pictureUrl: string | null;
  displayName?: string | null;
  projectCount?: number;
  followersCount?: number;
  followingCount?: number;
}

interface PublicProfilePageProps {
  profile: CreatorProfile;
  projects?: readonly ProfileProject[];
  projectsPending?: boolean;
  projectsError?: boolean;
  onRetryProjects?: () => void;
  followAction?: ReactNode;
}

function ProfileProjectArea({
  projects,
  pending,
  error,
  onRetry,
}: {
  projects?: readonly ProfileProject[];
  pending: boolean;
  error: boolean;
  onRetry?: () => void;
}) {
  // A list already on screen stays up. Loading and errors are only for the first fetch.
  if (projects !== undefined) return <ProfileProjects projects={projects} />;
  if (pending) {
    return (
      <p role="status" className="mt-7 text-sm text-muted-foreground">
        <LoaderCircle aria-hidden="true" className="mr-2 inline size-4 animate-spin" />
        Loading projects…
      </p>
    );
  }
  if (!error) return null;
  return (
    <div className="mt-7 rounded-2xl border px-6 py-10 text-center">
      <p role="alert" className="text-sm text-muted-foreground">
        Could not load projects.
      </p>
      <Button type="button" variant="outline" className="mt-4 h-10 px-4" onClick={onRetry}>
        Try again
      </Button>
    </div>
  );
}

export function ProfilePageFrame({ children }: { children: ReactNode }) {
  return (
    <div className="mx-auto w-full max-w-6xl px-4 pt-6 pb-14 sm:w-[85%] sm:px-0 sm:pt-7">
      {children}
    </div>
  );
}

// Profile data is fetched in the route.
export function PublicProfilePage({
  profile,
  projects,
  projectsPending = false,
  projectsError = false,
  onRetryProjects,
  followAction,
}: PublicProfilePageProps) {
  const currentProfile = useCurrentProfile();
  const name = profile.displayName?.trim() || profile.username;
  const isOwnProfile =
    currentProfile.data?.username.toLowerCase() === profile.username.toLowerCase();
  // Hide counts that have not been provided.
  const stats = [
    { label: "projects", value: projects?.length ?? profile.projectCount },
    { label: "followers", value: profile.followersCount },
    { label: "following", value: profile.followingCount },
  ].filter((stat): stat is { label: string; value: number } =>
    typeof stat.value === "number",
  );

  return (
    <ProfilePageFrame>
      <section aria-labelledby="profile-name" className="rounded-3xl border bg-card p-5 sm:p-6">
        <div className="flex flex-wrap items-start gap-5 sm:gap-6">
          <ProfileAvatar username={name} src={profile.pictureUrl} className="size-20 sm:size-22" />
          <div className="min-w-0 flex-1 basis-40 pt-0.5">
            <h1 id="profile-name" className="text-2xl font-bold wrap-anywhere sm:text-3xl">{name}</h1>
            {!!profile.bio?.trim() && <p className="mt-2 max-w-2xl text-sm leading-relaxed whitespace-pre-wrap wrap-anywhere sm:text-base">
                {profile.bio}
            </p>}
            {stats.length > 0 && (
              <dl className="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-sm">
                {stats.map(({ label, value }, index) => (
                  <div key={label} className={cn("flex gap-1.5", index > 0 && "border-l border-brand-mahogany/40 pl-5")}>
                    <dt className="order-2">
                      {label === "following" ? (
                        isOwnProfile ? (
                          <Link
                            to="/profile"
                            search={{ section: "following" }}
                            className="hover:text-brand-rust hover:underline"
                          >
                            {label}
                          </Link>
                        ) : (
                          <Link
                            to="/profile/$username/following"
                            params={{ username: profile.username }}
                            className="hover:text-brand-rust hover:underline"
                          >
                            {label}
                          </Link>
                        )
                      ) : label}
                    </dt>
                    <dd className="order-1 font-bold">{value.toLocaleString()}</dd>
                  </div>
                ))}
              </dl>
            )}
          </div>
          {followAction}
        </div>
      </section>

      <ProfileProjectArea
        projects={projects}
        pending={projectsPending}
        error={projectsError}
        onRetry={onRetryProjects}
      />
    </ProfilePageFrame>
  );
}
