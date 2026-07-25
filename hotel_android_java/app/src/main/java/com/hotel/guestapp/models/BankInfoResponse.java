package com.hotel.guestapp.models;

public class BankInfoResponse {
    public boolean success;
    public String holder_name;
    public String message;

    public boolean isSuccess() { return success; }
    public String getHolderName() { return holder_name; }
    public String getMessage() { return message; }
}
