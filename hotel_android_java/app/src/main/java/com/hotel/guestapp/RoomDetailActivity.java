package com.hotel.guestapp;

import android.app.DatePickerDialog;
import android.os.Bundle;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

import com.hotel.guestapp.models.BookingRequest;
import com.hotel.guestapp.models.BookingResponse;
import com.hotel.guestapp.network.RetrofitClient;

import java.util.Calendar;
import java.util.Locale;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class RoomDetailActivity extends AppCompatActivity {

    private int roomId;
    private String roomType, roomPrice, roomFeatures;
    private int roomBeds;
    private String checkInStr = "", checkOutStr = "";
    private TextView tvCheckInDate, tvCheckOutDate;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_room_detail);

        // Get data from Intent
        roomId = getIntent().getIntExtra("ROOM_ID", -1);
        roomType = getIntent().getStringExtra("ROOM_TYPE");
        roomPrice = getIntent().getStringExtra("ROOM_PRICE");
        roomBeds = getIntent().getIntExtra("ROOM_BEDS", 1);
        
        initViews();
    }

    private void initViews() {
        TextView tvTitle = findViewById(R.id.tvDetailRoomType);
        TextView tvPrice = findViewById(R.id.tvDetailPrice);
        ImageView ivImage = findViewById(R.id.ivDetailRoomImage);
        tvCheckInDate = findViewById(R.id.tvCheckInDate);
        tvCheckOutDate = findViewById(R.id.tvCheckOutDate);
        Button btnConfirm = findViewById(R.id.btnConfirmBooking);

        tvTitle.setText(roomType);
        tvPrice.setText(roomPrice);

        // Set Image
        if (roomType.toLowerCase().contains("فردية") || roomType.toLowerCase().contains("single")) {
            ivImage.setImageResource(R.drawable.room_single);
        } else if (roomType.toLowerCase().contains("مزدوجة") || roomType.toLowerCase().contains("double")) {
            ivImage.setImageResource(R.drawable.room_double);
        } else {
            ivImage.setImageResource(R.drawable.room_suite);
        }

        findViewById(R.id.btnSelectCheckIn).setOnClickListener(v -> showDatePicker(true));
        findViewById(R.id.btnSelectCheckOut).setOnClickListener(v -> showDatePicker(false));
        
        btnConfirm.setOnClickListener(v -> performBooking());
        
        findViewById(R.id.detailToolbar).setOnClickListener(v -> finish());
    }

    private void showDatePicker(boolean isCheckIn) {
        Calendar calendar = Calendar.getInstance();
        DatePickerDialog dialog = new DatePickerDialog(this, (view, year, month, dayOfMonth) -> {
            String date = String.format(Locale.US, "%d-%02d-%02d", year, month + 1, dayOfMonth);
            if (isCheckIn) {
                checkInStr = date;
                tvCheckInDate.setText(date);
            } else {
                checkOutStr = date;
                tvCheckOutDate.setText(date);
            }
        }, calendar.get(Calendar.YEAR), calendar.get(Calendar.MONTH), calendar.get(Calendar.DAY_OF_MONTH));
        dialog.show();
    }

    private void performBooking() {
        if (checkInStr.isEmpty() || checkOutStr.isEmpty()) {
            Toast.makeText(this, "يرجى اختيار التواريخ", Toast.LENGTH_SHORT).show();
            return;
        }

        android.content.SharedPreferences prefs = getSharedPreferences("HotelPrefs", MODE_PRIVATE);
        String token = prefs.getString("TOKEN", "");
        
        if (token.isEmpty()) {
            Toast.makeText(this, "يرجى تسجيل الدخول أولاً", Toast.LENGTH_SHORT).show();
            return;
        }

        String authHeader = "Bearer " + token;
        BookingRequest request = new BookingRequest(roomId, checkInStr, checkOutStr);
        
        RetrofitClient.getApiService().bookRoom(authHeader, request).enqueue(new Callback<BookingResponse>() {
            @Override
            public void onResponse(Call<BookingResponse> call, Response<BookingResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    if (response.body().isSuccess()) {
                        Toast.makeText(RoomDetailActivity.this, "تم الحجز بنجاح! رقم الحجز: " + response.body().getBookingId(), Toast.LENGTH_LONG).show();
                        finish();
                    } else {
                        Toast.makeText(RoomDetailActivity.this, response.body().getMessage(), Toast.LENGTH_SHORT).show();
                    }
                } else {
                    Toast.makeText(RoomDetailActivity.this, "فشل الحجز - تحقق من المواعيد", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(Call<BookingResponse> call, Throwable t) {
                Toast.makeText(RoomDetailActivity.this, "خطأ في الاتصال: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }
}
