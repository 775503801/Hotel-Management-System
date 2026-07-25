package com.hotel.guestapp.models;

public class WalletPaymentResponse {
    private boolean success;
    private String message;
    private double remaining_amount;

    public boolean isSuccess() { return success; }
    public String getMessage() { return message; }
    public double getRemainingAmount() { return remaining_amount; }
}
