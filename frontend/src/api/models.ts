// AI declaration: Below 50% AI-generated
// Backend API models, taken from the types generated from the OpenAPI schema.
// Regenerate them after changing a backend schema (see README, "API types").
import type { components } from "@/api/schema.gen";

type Schemas = components["schemas"];

// Auth
export type TokenResponse = Schemas["TokenResponse"];
export type UserResponse = Schemas["UserResponse"];
export type RegistrationInput = Schemas["UserCreate"];
export type EmailUpdate = Schemas["EmailChangeRequest"];
export type PasswordUpdate = Schemas["PasswordChangeRequest"];

// Profiles
export type PublicProfile = Schemas["PublicProfileResponse"];
export type AccountProfile = Schemas["AccountProfileResponse"];
export type ProfileUpdate = Schemas["ProfileUpdate"];
export type ProfilePictureUpload = Schemas["Body_upload_my_profile_picture_users_me_picture_post"];

// Follows
export type FollowingStatus = Schemas["FollowingStatusResponse"];
export type CreatorFollow = Schemas["CreatorFollowResponse"];
export type FollowingCreator = Schemas["FollowingCreatorResponse"];

// Projects
export type ProjectStatus = Schemas["ProjectStatus"];
export type ProjectCategory = Schemas["CategoryRead"];
export type ProjectTag = Schemas["TagRead"];
export type ProjectAuthor = Schemas["ProjectAuthorRead"];
export type ProjectBanner = Schemas["ProjectBannerRead"];
// The project form always sends every field, including those with backend defaults.
export type ProjectInput = Required<Schemas["ProjectCreate"]>;
export type ProjectResult = Schemas["ProjectRead"];
export type ProjectView = Schemas["ProjectDetailRead"];
export type DraftProject = Schemas["ProjectRead"] & { status: "DRAFT" };
export type OwnedProject = Schemas["ProjectRead"];

// Project updates
export type UpdateType = Schemas["UpdateType"];
export type UpdateSort = Schemas["UpdateSort"];
export type UpdateReferenceReason = Schemas["UpdateReferenceReason"];
export type UpdateReferenceCreate = Schemas["UpdateReferenceCreate"];
export type UpdateReferenceRead = Schemas["UpdateReferenceRead"];
export type UpdateMedia = Schemas["UpdateMediaRead"];
export type ProjectUpdate = Schemas["UpdateRead"];
export type UpdateHistoryPage = Schemas["UpdateHistoryPage"];
export type UpdateComment = Schemas["CommentRead"];
export type NewUpdateComment = Schemas["CommentCreate"];

// Project resources
export type ProjectResource = Schemas["ResourceRead"];
export type ProjectResourceLink = Schemas["ResourceLinkRead"];
