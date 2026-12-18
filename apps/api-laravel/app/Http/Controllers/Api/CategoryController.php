<?php

/**
 * Category Controller - Handles product categories
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/app/Http/Controllers/Api/CategoryController.php
 */

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\Category;
use Illuminate\Http\Request;
use Illuminate\Http\Response;

class CategoryController extends Controller
{
    /**
     * @OA\Get(
     *     path="/api/categories",
     *     summary="Get all categories",
     *     description="Retrieve all active categories with optional hierarchy",
     *     operationId="getCategories",
     *     tags={"Categories"},
     *     @OA\Parameter(
     *         name="hierarchy",
     *         in="query",
     *         description="Include category hierarchy",
     *         required=false,
     *         @OA\Schema(type="boolean", default=true)
     *     ),
     *     @OA\Parameter(
     *         name="include_empty",
     *         in="query", 
     *         description="Include categories without products",
     *         required=false,
     *         @OA\Schema(type="boolean", default=false)
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Categories retrieved successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="data", type="array",
     *                 @OA\Items(
     *                     @OA\Property(property="id", type="integer", example=1),
     *                     @OA\Property(property="name", type="string", example="Electronics"),
     *                     @OA\Property(property="slug", type="string", example="electronics"),
     *                     @OA\Property(property="description", type="string", example="Electronic devices and gadgets"),
     *                     @OA\Property(property="image_url", type="string", example="https://example.com/category.jpg"),
     *                     @OA\Property(property="products_count", type="integer", example=25),
     *                     @OA\Property(property="children", type="array",
     *                         @OA\Items(
     *                             @OA\Property(property="id", type="integer", example=2),
     *                             @OA\Property(property="name", type="string", example="Smartphones"),
     *                             @OA\Property(property="slug", type="string", example="smartphones")
     *                         )
     *                     )
     *                 )
     *             ),
     *             @OA\Property(property="meta", type="object",
     *                 @OA\Property(property="total", type="integer", example=10),
     *                 @OA\Property(property="hierarchy", type="boolean", example=true)
     *             )
     *         )
     *     )
     * )
     */
    public function index(Request $request)
    {
        try {
            $includeHierarchy = $request->boolean('hierarchy', true);
            $includeEmpty = $request->boolean('include_empty', false);
            $isAdmin = $request->boolean('admin', false);

            if ($includeHierarchy) {
                // Get root categories with their direct children only
                $query = Category::root();
                
                // Only filter to active categories if not admin request
                if (!$isAdmin) {
                    $query->active();
                }
                
                $categories = $query->with(['children' => function($childQuery) use ($includeEmpty, $isAdmin) {
                        $childQuery->limit(50); // Limit children to prevent memory issues
                        
                        // Only filter to active children if not admin request
                        if (!$isAdmin) {
                            $childQuery->active();
                        }
                        
                        if (!$includeEmpty) {
                            $childQuery->has('products');
                        }
                    }])
                                    ->when(!$includeEmpty, function($query) {
                                        $query->has('products');
                                    })
                                    ->orderBy('name')
                                    ->limit(100) // Limit root categories
                                    ->get();
            } else {
                // Get flat list of all categories
                $query = Category::query();
                
                // Only filter to active categories if not admin request
                if (!$isAdmin) {
                    $query->active();
                }
                
                $categories = $query->when(!$includeEmpty, function($query) {
                                        $query->has('products');
                                    })
                                    ->orderBy('name')
                                    ->get();
            }

            return response()->json([
                'data' => $categories,
                'meta' => [
                    'total' => $categories->count(),
                    'hierarchy' => $includeHierarchy,
                    'include_empty' => $includeEmpty
                ]
            ], Response::HTTP_OK);

        } catch (\Exception $e) {
            return response()->json([
                'message' => 'Failed to fetch categories',
                'error' => 'Something went wrong while fetching categories'
            ], Response::HTTP_INTERNAL_SERVER_ERROR);
        }
    }

}