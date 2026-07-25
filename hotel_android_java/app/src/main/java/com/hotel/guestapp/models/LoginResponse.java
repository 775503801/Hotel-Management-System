package com.hotel.guestapp.models;

public class LoginResponse {
    private boolean success;
    private String message;
    private String token;
    private CustomerInfo customer;
    private boolean requires_2fa;
    private int customer_id;

    public boolean isSuccess() { return success; }
    public String getMessage() { return message; }
    public String getToken() { return token; }
    public CustomerInfo getCustomer() { return customer; }
    public boolean isRequires2fa() { return requires_2fa; }
    public int getCustomerId() { return customer_id; }

    public static class CustomerInfo {
        private int id;
        private String full_name;
        public String getFullName() { return full_name; }
    }
}
