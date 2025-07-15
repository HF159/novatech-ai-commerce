<?php

namespace App\Mail;

use Illuminate\Bus\Queueable;
use Illuminate\Mail\Mailable;
use Illuminate\Queue\SerializesModels;

class CustomBusinessEmail extends Mailable
{
    use Queueable, SerializesModels;

    public $subject;
    public $messageContent;
    public $recipientName;
    public $senderName;
    public $fromEmail;

    /**
     * Create a new message instance.
     */
    public function __construct(string $subject, string $messageContent, string $recipientName, string $senderName = null, string $fromEmail = null)
    {
        $this->subject = $subject;
        $this->messageContent = $messageContent;
        $this->recipientName = $recipientName;
        $this->senderName = $senderName ?? config('app.name', 'Laravel E-commerce');
        $this->fromEmail = $fromEmail ?? config('mail.from.address');
    }

    /**
     * Build the message.
     */
    public function build()
    {
        return $this->subject($this->subject)
                   ->from($this->fromEmail, $this->senderName)
                   ->view('emails.custom-business-email')
                   ->with([
                       'messageContent' => $this->messageContent,
                       'recipientName' => $this->recipientName,
                       'senderName' => $this->senderName,
                   ]);
    }
}