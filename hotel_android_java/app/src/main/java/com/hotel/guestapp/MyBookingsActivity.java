package com.hotel.guestapp;

import android.os.Bundle;
import android.view.View;
import android.widget.ProgressBar;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import com.hotel.guestapp.adapters.BookingAdapter;
import com.hotel.guestapp.models.MyBookingsResponse;
import com.hotel.guestapp.network.RetrofitClient;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class MyBookingsActivity extends AppCompatActivity {

    private RecyclerView rvBookings;
    private BookingAdapter adapter;
    private ProgressBar progressBar;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_my_bookings);

        rvBookings = findViewById(R.id.rvMyBookings);
        progressBar = findViewById(R.id.pbBookings);
        rvBookings.setLayoutManager(new LinearLayoutManager(this));

        findViewById(R.id.toolbarMyBookings).setOnClickListener(v -> finish());

        loadMyBookings();
    }

    private void loadMyBookings() {
        android.content.SharedPreferences prefs = getSharedPreferences("HotelPrefs", MODE_PRIVATE);
        String token = prefs.getString("TOKEN", "");

        if (token.isEmpty()) {
            Toast.makeText(this, "يرجى تسجيل الدخول", Toast.LENGTH_SHORT).show();
            return;
        }

        progressBar.setVisibility(View.VISIBLE);
        String authHeader = "Bearer " + token;

        RetrofitClient.getApiService().getMyBookings(authHeader).enqueue(new Callback<MyBookingsResponse>() {
            @Override
            public void onResponse(Call<MyBookingsResponse> call, Response<MyBookingsResponse> response) {
                progressBar.setVisibility(View.GONE);
                if (response.isSuccessful() && response.body() != null) {
                    adapter = new BookingAdapter(response.body().getBookings());
                    rvBookings.setAdapter(adapter);
                } else {
                    Toast.makeText(MyBookingsActivity.this, "فشل جلب الحجوزات", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(Call<MyBookingsResponse> call, Throwable t) {
                progressBar.setVisibility(View.GONE);
                Toast.makeText(MyBookingsActivity.this, "خطأ: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }
}
