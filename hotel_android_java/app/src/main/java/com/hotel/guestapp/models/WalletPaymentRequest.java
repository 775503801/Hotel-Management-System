package com.hotel.guestapp.models;

public class WalletPaymentRequest {
    private String booking_number;
    private String wallet_type;
    private double amount;

    public WalletPaymentRequest(String booking_number, String wallet_type, double amount) {
        this.booking_number = booking_number;
        this.wallet_type = wallet_type;
        this.amount = amount;
    }
}
