package com.hotel.guestapp.network;

import com.hotel.guestapp.models.LoginRequest;
import com.hotel.guestapp.models.LoginResponse;
import com.hotel.guestapp.models.BookingRequest;
import com.hotel.guestapp.models.BookingResponse;
import com.hotel.guestapp.models.MyBookingsResponse;
import com.hotel.guestapp.models.RoomResponse;
import com.hotel.guestapp.models.ServiceOrderRequest;
import com.hotel.guestapp.models.ServiceOrderResponse;
import com.hotel.guestapp.models.RegisterRequest;
import com.hotel.guestapp.models.RegisterResponse;
import com.hotel.guestapp.models.OtpRequest;
import com.hotel.guestapp.models.WalletPaymentRequest;
import com.hotel.guestapp.models.WalletPaymentResponse;
import com.hotel.guestapp.models.BankInfoResponse;
import com.hotel.guestapp.models.BankPayRequest;
import com.hotel.guestapp.models.BankPayResponse;

import retrofit2.Call;
import retrofit2.http.Body;
import retrofit2.http.GET;
import retrofit2.http.Header;
import retrofit2.http.POST;
import retrofit2.http.Path;

public interface ApiService {
    @POST("api/v1/login")
    Call<LoginResponse> login(@Body LoginRequest request);

    @POST("api/v1/register")
    Call<RegisterResponse> register(@Body RegisterRequest request);

    @POST("api/v1/verify-otp")
    Call<LoginResponse> verifyOtp(@Body OtpRequest request);

    @GET("api/v1/rooms")
    Call<RoomResponse> getRooms();

    @POST("api/v1/book")
    Call<BookingResponse> bookRoom(@Header("Authorization") String token, @Body BookingRequest request);

    @GET("api/v1/my-bookings")
    Call<MyBookingsResponse> getMyBookings(@Header("Authorization") String token);

    @POST("api/v1/order-service")
    Call<ServiceOrderResponse> orderService(@Header("Authorization") String token, @Body ServiceOrderRequest request);

    @POST("api/v1/pay-wallet")
    Call<WalletPaymentResponse> payWallet(@Header("Authorization") String token, @Body WalletPaymentRequest request);

    @GET("api/v1/bank/account-info/{account_number}")
    Call<BankInfoResponse> getBankAccountInfo(@Path("account_number") String accNum);

    @POST("api/v1/bank/pay-initiate")
    Call<BankPayResponse> bankPayInitiate(@Header("Authorization") String token, @Body BankPayRequest request);

    @POST("api/v1/bank/pay-confirm")
    Call<BankPayResponse> bankPayConfirm(@Header("Authorization") String token, @Body BankPayRequest request);
}
