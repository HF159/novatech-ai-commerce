<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Mail\CustomAdminEmail;
use App\Mail\CustomBusinessEmail;
use App\Models\User;
use App\Models\Coupon;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Mail;
use Illuminate\Support\Facades\Validator;
use Illuminate\Support\Str;

class AdminEmailController extends Controller
{
    /**
     * @OA\Post(
     *     path="/api/admin/send-email",
     *     summary="Send custom email to users with optional dynamic coupon creation",
     *     description="Send custom email to specific users or all users. Can create coupons on-the-fly or use existing ones.",
     *     operationId="sendCustomEmail",
     *     tags={"Admin Email"},
     *     security={{"sanctum":{}}},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\MediaType(
     *             mediaType="application/json",
     *             @OA\Schema(
     *                 @OA\Property(property="subject", type="string", example="Special Offer Just For You!"),
     *                 @OA\Property(property="message", type="string", example="We have a special offer for our valued customers..."),
     *                 @OA\Property(property="recipients", type="array", @OA\Items(type="integer"), example={1, 2, 3}, description="Array of user IDs. Leave empty if send_to_all is true"),
     *                 @OA\Property(property="send_to_all", type="boolean", example=false, description="Send to all users"),
     *                 @OA\Property(property="coupon_id", type="integer", example=1, description="Optional existing coupon ID"),
     *                 @OA\Property(property="create_coupon", type="object", description="Create new coupon for this email",
     *                     @OA\Property(property="code", type="string", example="WELCOME20", description="Optional custom code"),
     *                     @OA\Property(property="discount_type", type="string", enum={"percentage", "fixed"}, example="percentage"),
     *                     @OA\Property(property="discount_amount", type="number", example=20.00),
     *                     @OA\Property(property="usage_limit", type="integer", example=1, description="Number of uses (default: 1)"),
     *                     @OA\Property(property="expires_in_hours", type="integer", example=24, description="Hours until expiration (default: 24)"),
     *                     @OA\Property(property="description", type="string", example="AI-generated special offer")
     *                 )
     *             )
     *         )
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Email sent successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="message", type="string", example="Email sent successfully to 15 users"),
     *             @OA\Property(property="sent_count", type="integer", example=15),
     *             @OA\Property(property="failed_count", type="integer", example=0),
     *             @OA\Property(property="failed_emails", type="array", @OA\Items(type="string")),
     *             @OA\Property(property="coupon_created", type="object", description="Details of created coupon if any")
     *         )
     *     ),
     *     @OA\Response(
     *         response=400,
     *         description="Bad request"
     *     ),
     *     @OA\Response(
     *         response=401,
     *         description="Unauthorized"
     *     ),
     *     @OA\Response(
     *         response=403,
     *         description="Forbidden - Admin access required"
     *     )
     * )
     */
    public function sendCustomEmail(Request $request)
    {
        $validator = Validator::make($request->all(), [
            'subject' => 'required|string|max:255',
            'message' => 'required|string|max:10000',
            'recipients' => 'nullable|array',
            'recipients.*' => 'integer|exists:users,id',
            'send_to_all' => 'boolean',
            'coupon_id' => 'nullable|integer|exists:coupons,id',
            'create_coupon' => 'nullable|array',
            'create_coupon.code' => 'nullable|string|max:50|unique:coupons,code',
            'create_coupon.discount_type' => 'required_with:create_coupon|in:percentage,fixed',
            'create_coupon.discount_amount' => 'required_with:create_coupon|numeric|min:0',
            'create_coupon.usage_limit' => 'nullable|integer|min:1',
            'create_coupon.expires_in_hours' => 'nullable|integer|min:1|max:8760',
            'create_coupon.description' => 'nullable|string|max:1000'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation error',
                'errors' => $validator->errors()
            ], 400);
        }

        $subject = $request->subject;
        $message = $request->message;
        $sendToAll = $request->send_to_all ?? false;
        $couponCreated = null;

        // Handle coupon logic
        $coupon = null;
        if ($request->create_coupon) {
            // Create new coupon
            $couponData = $request->create_coupon;
            
            // Validate percentage discount
            if ($couponData['discount_type'] === 'percentage' && $couponData['discount_amount'] > 100) {
                return response()->json([
                    'message' => 'Percentage discount cannot exceed 100%'
                ], 400);
            }

            // Generate unique code if not provided
            $code = $couponData['code'] ?? null;
            if (!$code) {
                do {
                    $code = strtoupper(Str::random(8));
                } while (Coupon::where('code', $code)->exists());
            }

            $expiresInHours = $couponData['expires_in_hours'] ?? 24;
            
            $coupon = Coupon::create([
                'code' => $code,
                'discount_type' => $couponData['discount_type'],
                'discount_amount' => $couponData['discount_amount'],
                'usage_limit' => $couponData['usage_limit'] ?? 1,
                'expires_at' => now()->addHours($expiresInHours),
                'description' => $couponData['description'] ?? 'AI-generated coupon',
                'is_active' => true,
                'used_count' => 0
            ]);
            
            $couponCreated = $coupon;
        } elseif ($request->coupon_id) {
            // Use existing coupon
            $coupon = Coupon::find($request->coupon_id);
            if (!$coupon) {
                return response()->json([
                    'message' => 'Coupon not found'
                ], 404);
            }
        }

        // Get recipients
        $users = collect();
        if ($sendToAll) {
            $users = User::where('role', 'user')->get();
        } elseif ($request->recipients && count($request->recipients) > 0) {
            $users = User::whereIn('id', $request->recipients)->get();
        } else {
            return response()->json([
                'message' => 'No recipients specified. Please provide recipient IDs or set send_to_all to true.'
            ], 400);
        }

        if ($users->isEmpty()) {
            return response()->json([
                'message' => 'No valid recipients found'
            ], 400);
        }

        // Send emails
        $sentCount = 0;
        $failedCount = 0;
        $failedEmails = [];

        foreach ($users as $user) {
            try {
                Mail::to($user->email)->send(new CustomAdminEmail(
                    $subject,
                    $message,
                    $user->name,
                    $coupon
                ));
                $sentCount++;
            } catch (\Exception $e) {
                $failedCount++;
                $failedEmails[] = $user->email;
                \Log::error('Failed to send email to ' . $user->email . ': ' . $e->getMessage());
            }
        }

        $response = [
            'message' => "Email sent successfully to {$sentCount} users",
            'sent_count' => $sentCount,
            'failed_count' => $failedCount,
            'failed_emails' => $failedEmails
        ];

        if ($couponCreated) {
            $response['coupon_created'] = $couponCreated;
        }

        return response()->json($response);
    }

    /**
     * @OA\Post(
     *     path="/api/admin/send-email-to-user",
     *     summary="Send personalized email to specific user",
     *     description="Send a personalized email to a specific user - perfect for AI customer service",
     *     operationId="sendEmailToUser",
     *     tags={"Admin Email"},
     *     security={{"sanctum":{}}},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\MediaType(
     *             mediaType="application/json",
     *             @OA\Schema(
     *                 @OA\Property(property="user_id", type="integer", example=1, description="Target user ID"),
     *                 @OA\Property(property="user_email", type="string", example="john@example.com", description="Alternative to user_id"),
     *                 @OA\Property(property="subject", type="string", example="Thank you for your inquiry!"),
     *                 @OA\Property(property="message", type="string", example="Hi John! Thanks for reaching out. Here's the information you requested..."),
     *                 @OA\Property(property="include_coupon", type="boolean", example=true, description="Include a personalized coupon"),
     *                 @OA\Property(property="coupon_discount", type="number", example=10.00, description="Discount amount if creating coupon"),
     *                 @OA\Property(property="coupon_type", type="string", enum={"percentage", "fixed"}, example="percentage", description="Discount type if creating coupon")
     *             )
     *         )
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Email sent successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="message", type="string", example="Email sent successfully to john@example.com"),
     *             @OA\Property(property="coupon_created", type="object", description="Details of created coupon if any")
     *         )
     *     )
     * )
     */
    public function sendEmailToUser(Request $request)
    {
        $validator = Validator::make($request->all(), [
            'user_id' => 'nullable|integer|exists:users,id',
            'user_email' => 'nullable|email|exists:users,email',
            'subject' => 'required|string|max:255',
            'message' => 'required|string|max:10000',
            'include_coupon' => 'boolean',
            'coupon_discount' => 'nullable|numeric|min:0',
            'coupon_type' => 'nullable|in:percentage,fixed'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation error',
                'errors' => $validator->errors()
            ], 400);
        }

        // Find user by ID or email
        $user = null;
        if ($request->user_id) {
            $user = User::find($request->user_id);
        } elseif ($request->user_email) {
            $user = User::where('email', $request->user_email)->first();
        }

        if (!$user) {
            return response()->json([
                'message' => 'User not found. Please provide user_id or user_email.'
            ], 404);
        }

        $subject = $request->subject;
        $message = $request->message;
        $coupon = null;
        $couponCreated = null;

        // Create personalized coupon if requested
        if ($request->include_coupon && $request->coupon_discount) {
            $couponType = $request->coupon_type ?? 'percentage';
            
            // Validate percentage discount
            if ($couponType === 'percentage' && $request->coupon_discount > 100) {
                return response()->json([
                    'message' => 'Percentage discount cannot exceed 100%'
                ], 400);
            }

            // Generate unique code
            do {
                $code = strtoupper(Str::random(8));
            } while (Coupon::where('code', $code)->exists());

            $coupon = Coupon::create([
                'code' => $code,
                'discount_type' => $couponType,
                'discount_amount' => $request->coupon_discount,
                'usage_limit' => 1, // Single use for personalized coupons
                'expires_at' => now()->addHours(48), // 48 hours expiration
                'description' => "Personalized coupon for {$user->name}",
                'is_active' => true,
                'used_count' => 0
            ]);
            
            $couponCreated = $coupon;
        }

        // Send email
        try {
            // Use the provided user_email parameter if available, otherwise use the database user email
            $emailAddress = $request->user_email ?? $user->email;
            
            Mail::to($emailAddress)->send(new CustomAdminEmail(
                $subject,
                $message,
                $user->name,
                $coupon
            ));

            $response = [
                'message' => "Email sent successfully to {$emailAddress}"
            ];

            if ($couponCreated) {
                $response['coupon_created'] = $couponCreated;
            }

            return response()->json($response);
        } catch (\Exception $e) {
            \Log::error('Failed to send email to ' . $user->email . ': ' . $e->getMessage());
            return response()->json([
                'message' => 'Failed to send email',
                'error' => $e->getMessage()
            ], 500);
        }
    }

    /**
     * @OA\Get(
     *     path="/api/admin/users/for-email",
     *     summary="Get users for email selection",
     *     description="Get list of users that can receive emails",
     *     operationId="getUsersForEmail",
     *     tags={"Admin Email"},
     *     security={{"sanctum":{}}},
     *     @OA\Parameter(
     *         name="search",
     *         in="query",
     *         description="Search users by name or email",
     *         required=false,
     *         @OA\Schema(type="string")
     *     ),
     *     @OA\Parameter(
     *         name="limit",
     *         in="query",
     *         description="Number of users to return",
     *         required=false,
     *         @OA\Schema(type="integer", default=50)
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="List of users",
     *         @OA\JsonContent(
     *             @OA\Property(property="users", type="array", @OA\Items(
     *                 @OA\Property(property="id", type="integer", example=1),
     *                 @OA\Property(property="name", type="string", example="John Doe"),
     *                 @OA\Property(property="email", type="string", example="john@example.com"),
     *                 @OA\Property(property="created_at", type="string", example="2024-01-01 00:00:00")
     *             )),
     *             @OA\Property(property="total_users", type="integer", example=150)
     *         )
     *     )
     * )
     */
    public function getUsersForEmail(Request $request)
    {
        $search = $request->get('search', '');
        $limit = $request->get('limit', 50);
        
        $query = User::where('role', 'user');
        
        if ($search) {
            $query->where(function($q) use ($search) {
                $q->where('name', 'like', "%{$search}%")
                  ->orWhere('email', 'like', "%{$search}%");
            });
        }
        
        $users = $query->select('id', 'name', 'email', 'created_at')
                      ->orderBy('created_at', 'desc')
                      ->limit($limit)
                      ->get();
        
        $totalUsers = User::where('role', 'user')->count();
        
        return response()->json([
            'users' => $users,
            'total_users' => $totalUsers
        ]);
    }

    /**
     * @OA\Post(
     *     path="/api/admin/send-custom-email",
     *     summary="Send fully custom email to any recipient",
     *     description="Send a completely custom email to any email address - perfect for business communications, inquiries, or AI-generated responses",
     *     operationId="sendFullyCustomEmail",
     *     tags={"Admin Email"},
     *     security={{"sanctum":{}}},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\MediaType(
     *             mediaType="application/json",
     *             @OA\Schema(
     *                 @OA\Property(property="to_email", type="string", format="email", example="customer@example.com", description="Recipient email address"),
     *                 @OA\Property(property="to_name", type="string", example="John Doe", description="Recipient name (optional)"),
     *                 @OA\Property(property="subject", type="string", example="Thank you for your inquiry", description="Email subject"),
     *                 @OA\Property(property="message", type="string", example="Hello!\n\nThank you for reaching out to us. We've received your inquiry and will get back to you soon.\n\nBest regards,\nThe Team", description="Email message content"),
     *                 @OA\Property(property="from_name", type="string", example="Customer Support", description="Sender name (optional)")
     *             )
     *         )
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Email sent successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="message", type="string", example="Email sent successfully to customer@example.com"),
     *             @OA\Property(property="recipient", type="string", example="customer@example.com"),
     *             @OA\Property(property="subject", type="string", example="Thank you for your inquiry")
     *         )
     *     ),
     *     @OA\Response(
     *         response=400,
     *         description="Bad request"
     *     ),
     *     @OA\Response(
     *         response=401,
     *         description="Unauthorized"
     *     ),
     *     @OA\Response(
     *         response=403,
     *         description="Forbidden - Admin access required"
     *     ),
     *     @OA\Response(
     *         response=500,
     *         description="Failed to send email"
     *     )
     * )
     */
    public function sendFullyCustomEmail(Request $request)
    {
        $validator = Validator::make($request->all(), [
            'to_email' => 'required|email',
            'to_name' => 'nullable|string|max:255',
            'subject' => 'required|string|max:255',
            'message' => 'required|string|max:10000',
            'from_name' => 'nullable|string|max:255'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation error',
                'errors' => $validator->errors()
            ], 400);
        }

        $toEmail = $request->to_email;
        $toName = $request->to_name ?? 'Valued Customer';
        $subject = $request->subject;
        $message = $request->message;
        $fromName = $request->from_name ?? config('app.name', 'Laravel E-commerce');

        try {
            Mail::to($toEmail)->send(new CustomBusinessEmail(
                $subject,
                $message,
                $toName,
                $fromName
            ));

            return response()->json([
                'message' => "Email sent successfully to {$toEmail}",
                'recipient' => $toEmail,
                'subject' => $subject
            ]);
        } catch (\Exception $e) {
            \Log::error('Failed to send custom email to ' . $toEmail . ': ' . $e->getMessage());
            return response()->json([
                'message' => 'Failed to send email',
                'error' => $e->getMessage()
            ], 500);
        }
    }
}