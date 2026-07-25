package com.hotel.guestapp.models;

public class BankPayResponse {
    public boolean success;
    public String message;
    public int pending_id;
    public double remaining_amount;

    public boolean isSuccess() { return success; }
    public String getMessage() { return message; }
    public int getPendingId() { return pending_id; }
    public double getRemainingAmount() { return remaining_amount; }
}
