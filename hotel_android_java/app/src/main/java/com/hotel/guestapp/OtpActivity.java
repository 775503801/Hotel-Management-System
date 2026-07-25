package com.hotel.guestapp;

import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import com.google.android.material.textfield.TextInputEditText;
import com.hotel.guestapp.models.LoginResponse;
import com.hotel.guestapp.models.OtpRequest;
import com.hotel.guestapp.network.RetrofitClient;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class OtpActivity extends AppCompatActivity {

    private TextInputEditText etOtp;
    private Button btnVerify;
    private int customerId;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_otp);

        etOtp = findViewById(R.id.etOtpCode);
        btnVerify = findViewById(R.id.btnVerifyOtp);

        customerId = getIntent().getIntExtra("CUSTOMER_ID", -1);

        btnVerify.setOnClickListener(v -> {
            String code = etOtp.getText().toString().trim();
            if (code.length() != 6) {
                Toast.makeText(this, "يرجى إدخال الرمز المكون من 6 أرقام", Toast.LENGTH_SHORT).show();
                return;
            }
            verifyCode(code);
        });
    }

    private void verifyCode(String otp) {
        OtpRequest request = new OtpRequest(customerId, otp);
        RetrofitClient.getApiService().verifyOtp(request).enqueue(new Callback<LoginResponse>() {
            @Override
            public void onResponse(Call<LoginResponse> call, Response<LoginResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    LoginResponse res = response.body();
                    if (res.isSuccess()) {
                        Toast.makeText(OtpActivity.this, "تم التحقق بنجاح! مرحباً بك.", Toast.LENGTH_SHORT).show();
                        
                        // حفظ التوكن
                        getSharedPreferences("HotelPrefs", MODE_PRIVATE)
                                .edit().putString("TOKEN", res.getToken()).apply();

                        // التوجه للرئيسية
                        startActivity(new Intent(OtpActivity.this, HomeActivity.class)
                                .putExtra("GUEST_NAME", res.getCustomer().getFullName()));
                        finishAffinity(); // إغلاق كل الصفحات السابقة
                    } else {
                        Toast.makeText(OtpActivity.this, res.getMessage(), Toast.LENGTH_SHORT).show();
                    }
                } else {
                    Toast.makeText(OtpActivity.this, "فشل التحقق", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(Call<LoginResponse> call, Throwable t) {
                Toast.makeText(OtpActivity.this, "خطأ: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }
}
