package com.hotel.guestapp;

import android.os.Bundle;
import android.widget.Button;
import android.widget.EditText;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

import com.hotel.guestapp.models.LoginRequest;
import com.hotel.guestapp.models.LoginResponse;
import com.hotel.guestapp.network.RetrofitClient;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class MainActivity extends AppCompatActivity {

    private EditText etPhone, etPassword;
    private Button btnLogin;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        etPhone = findViewById(R.id.etPhone);
        etPassword = findViewById(R.id.etPassword);
        btnLogin = findViewById(R.id.btnLogin);

        btnLogin.setOnClickListener(v -> {
            String phone = etPhone.getText().toString().strip();
            String password = etPassword.getText().toString().strip();

            if (phone.isEmpty() || password.isEmpty()) {
                Toast.makeText(this, "يرجى ملء جميع الحقول", Toast.LENGTH_SHORT).show();
                return;
            }

            performLogin(phone, password);
        });

        findViewById(R.id.btnGoToRegister).setOnClickListener(v -> {
            startActivity(new android.content.Intent(this, RegisterActivity.class));
        });
    }

    private void performLogin(String phone, String password) {
        LoginRequest request = new LoginRequest(phone, password);
        
        RetrofitClient.getApiService().login(request).enqueue(new Callback<LoginResponse>() {
            @Override
            public void onResponse(Call<LoginResponse> call, Response<LoginResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    LoginResponse loginResponse = response.body();
                    if (loginResponse.isSuccess()) {
                        if (loginResponse.isRequires2fa()) {
                            // التوجه لصفحة الـ OTP
                            android.content.Intent intent = new android.content.Intent(MainActivity.this, OtpActivity.class);
                            intent.putExtra("CUSTOMER_ID", loginResponse.getCustomerId());
                            startActivity(intent);
                        } else {
                            // تسجيل دخول مباشر (إذا لم يكن 2FA مفعلاً لهذه الحالة)
                            String fullName = loginResponse.getCustomer().getFullName();
                            Toast.makeText(MainActivity.this, "مرحباً " + fullName, Toast.LENGTH_LONG).show();
                            
                            android.content.SharedPreferences prefs = getSharedPreferences("HotelPrefs", MODE_PRIVATE);
                            prefs.edit().putString("TOKEN", loginResponse.getToken()).apply();

                            android.content.Intent intent = new android.content.Intent(MainActivity.this, HomeActivity.class);
                            intent.putExtra("GUEST_NAME", fullName);
                            startActivity(intent);
                            finish();
                        }
                    } else {
                        Toast.makeText(MainActivity.this, loginResponse.getMessage(), Toast.LENGTH_SHORT).show();
                    }
                } else {
                    try {
                        String errorBody = response.errorBody().string();
                        org.json.JSONObject jsonObject = new org.json.JSONObject(errorBody);
                        String message = jsonObject.optString("message", "فشل تسجيل الدخول");
                        Toast.makeText(MainActivity.this, message, Toast.LENGTH_LONG).show();
                    } catch (Exception e) {
                        Toast.makeText(MainActivity.this, "فشل تسجيل الدخول", Toast.LENGTH_SHORT).show();
                    }
                }
            }

            @Override
            public void onFailure(Call<LoginResponse> call, Throwable t) {
                Toast.makeText(MainActivity.this, "خطأ في الاتصال: " + t.getMessage(), Toast.LENGTH_LONG).show();
            }
        });
    }
}