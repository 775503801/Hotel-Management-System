package com.hotel.guestapp.models;

public class RegisterResponse {
    private boolean success;
    private String message;
    private int customer_id;

    public boolean isSuccess() { return success; }
    public String getMessage() { return message; }
    public int getCustomerId() { return customer_id; }
}
