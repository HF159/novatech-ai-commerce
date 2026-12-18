<?php

namespace App\Mail;

use Illuminate\Bus\Queueable;
use Illuminate\Mail\Mailable;
use Illuminate\Queue\SerializesModels;
use App\Models\Coupon;

class CustomAdminEmail extends Mailable
{
    use Queueable, SerializesModels;

    public $subject;
    public $messageContent;
    public $recipientName;
    public $coupon;

    /**
     * Create a new message instance.
     */
    public function __construct(string $subject, string $messageContent, string $recipientName, ?Coupon $coupon = null)
    {
        $this->subject = $subject;
        $this->messageContent = $messageContent;
        $this->recipientName = $recipientName;
        $this->coupon = $coupon;
    }

    /**
     * Build the message.
     */
    public function build()
    {
        return $this->subject($this->subject)
                   ->view('emails.custom-admin-email')
                   ->with([
                       'messageContent' => $this->messageContent,
                       'recipientName' => $this->recipientName,
                       'coupon' => $this->coupon,
                   ]);
    }
}