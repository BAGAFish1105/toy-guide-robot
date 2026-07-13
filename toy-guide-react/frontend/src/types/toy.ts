export interface Toy {
  product_id: string;
  toy_name: string;
  category: string;
  sub_category: string;
  age_min: number;
  age_max: number;
  price_min: number;
  price_max: number;
  budget_level: string;
  gender_preference: string;
  interests: string;
  purchase_scenarios: string;
  ability_focus: string;
  selling_points: string;
  safety_notes: string;
  demo_script: string;
  shelf_area: string;
  shelf_id?: string | null;
  tags: string;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface VisionStatus {
  ready: boolean;
  backend: "siglip";
  class_count: number;
  index_exists: boolean;
}

export interface VisionSample {
  label: string;
  name: string;
  image_url: string;
}

export interface VisionCandidate {
  label: string;
  name: string;
  score: number;
  gallery_image_url: string;
}

export interface VisionResult {
  status: "matched" | "uncertain" | "unknown";
  backend: "siglip";
  margin: number;
  inference_ms: number;
  candidates: VisionCandidate[];
}
