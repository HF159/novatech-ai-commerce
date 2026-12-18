export interface CategoryAPI {
  id: string | number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  products_count?: number;
  created_at?: string;
  updated_at?: string;
}