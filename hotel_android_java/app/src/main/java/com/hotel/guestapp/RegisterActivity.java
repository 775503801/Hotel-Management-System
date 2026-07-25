package com.hotel.guestapp;

import android.content.Intent;
import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.widget.Button;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import com.google.android.material.textfield.TextInputEditText;
import com.google.android.material.textfield.TextInputLayout;
import com.hotel.guestapp.models.RegisterRequest;
import com.hotel.guestapp.models.RegisterResponse;
import com.hotel.guestapp.network.RetrofitClient;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class RegisterActivity extends AppCompatActivity {

    private TextInputEditText etName, etEmail, etPhone, etIdCard, etPassword;
    private TextInputLayout tilName, tilEmail, tilPhone, tilIdCard, tilPassword;
    private Button btnRegister;
    
    // حالة التحقق لكل حقل
    private boolean isNameValid = false;
    private boolean isEmailValid = false;
    private boolean isPhoneValid = false;
    private boolean isIdCardValid = false;
    private boolean isPasswordValid = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_register);

        // Initialize views
        etName = findViewById(R.id.etRegName);
        etEmail = findViewById(R.id.etRegEmail);
        etPhone = findViewById(R.id.etRegPhone);
        etIdCard = findViewById(R.id.etRegIdCard);
        etPassword = findViewById(R.id.etRegPassword);
        btnRegister = findViewById(R.id.btnRegister);
        
        // Get TextInputLayouts
        tilName = (TextInputLayout) etName.getParent().getParent();
        tilEmail = (TextInputLayout) etEmail.getParent().getParent();
        tilPhone = (TextInputLayout) etPhone.getParent().getParent();
        tilIdCard = (TextInputLayout) etIdCard.getParent().getParent();
        tilPassword = (TextInputLayout) etPassword.getParent().getParent();
        
        // Add real-time validation
        setupRealTimeValidation();

        btnRegister.setOnClickListener(v -> {
            if (validateAllFields()) {
                String name = etName.getText().toString().trim();
                String email = etEmail.getText().toString().trim();
                String phone = etPhone.getText().toString().trim();
                String idCard = etIdCard.getText().toString().trim();
                String password = etPassword.getText().toString().trim();
                performRegister(name, email, phone, idCard, password);
            }
        });
    }
    
    private void setupRealTimeValidation() {
        // التحقق الفوري من الاسم
        etName.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {}
            @Override
            public void afterTextChanged(Editable s) {
                String name = s.toString().trim();
                if (name.length() < 3) {
                    tilName.setError("الاسم يجب أن يكون 3 أحرف على الأقل");
                    isNameValid = false;
                } else {
                    tilName.setError(null);
                    isNameValid = true;
                }
                updateButtonState();
            }
        });
        
        // التحقق الفوري من البريد الإلكتروني
        etEmail.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {}
            @Override
            public void afterTextChanged(Editable s) {
                String email = s.toString().trim();
                if (!android.util.Patterns.EMAIL_ADDRESS.matcher(email).matches()) {
                    tilEmail.setError("صيغة البريد الإلكتروني غير صحيحة");
                    isEmailValid = false;
                } else {
                    tilEmail.setError(null);
                    isEmailValid = true;
                }
                updateButtonState();
            }
        });
        
        // التحقق الفوري من رقم الهاتف اليمني
        etPhone.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {}
            @Override
            public void afterTextChanged(Editable s) {
                String phone = s.toString().trim().replaceAll("[^0-9]", "");
                
                if (phone.length() > 0 && !phone.startsWith("7")) {
                    tilPhone.setError("⚠️ أرقام الهواتف اليمنية تبدأ بالرقم 7");
                    isPhoneValid = false;
                } else if (phone.length() > 0 && phone.length() != 9) {
                    tilPhone.setError("رقم الهاتف يجب أن يكون 9 أرقام (مثال: 771234567)");
                    isPhoneValid = false;
                } else if (phone.length() == 9) {
                    tilPhone.setError(null);
                    tilPhone.setHelperText("✓ رقم صحيح");
                    isPhoneValid = true;
                } else {
                    tilPhone.setError(null);
                    tilPhone.setHelperText("أدخل رقمك بدون كود الدولة");
                    isPhoneValid = false;
                }
                updateButtonState();
            }
        });
        
        // التحقق الفوري من رقم البطاقة الوطنية
        etIdCard.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {}
            @Override
            public void afterTextChanged(Editable s) {
                String idCard = s.toString().trim().replaceAll("[^0-9]", "");
                
                if (idCard.length() > 0 && !idCard.startsWith("100") && !idCard.startsWith("400")) {
                    if (idCard.startsWith("4")) {
                        tilIdCard.setError("بطاقات الائتمان تبدأ بـ 400...");
                    } else if (idCard.startsWith("1")) {
                        tilIdCard.setError("البطاقة الوطنية تبدأ بـ 100...");
                    } else {
                        tilIdCard.setError("⚠️ رقم البطاقة يجب أن يبدأ بـ 100 (وطنية) أو 400 (ائتمان)");
                    }
                    isIdCardValid = false;
                } else if (idCard.length() > 0 && idCard.length() < 10) {
                    tilIdCard.setError("رقم البطاقة يجب أن يكون 10 أرقام على الأقل");
                    isIdCardValid = false;
                } else if (idCard.length() >= 10) {
                    tilIdCard.setError(null);
                    if (idCard.startsWith("100")) {
                        tilIdCard.setHelperText("✓ بطاقة وطنية");
                    } else if (idCard.startsWith("400")) {
                        tilIdCard.setHelperText("✓ بطاقة ائتمان");
                    }
                    isIdCardValid = true;
                } else {
                    tilIdCard.setError(null);
                    tilIdCard.setHelperText("أدخل رقم البطاقة الوطنية أو بطاقة الائتمان");
                    isIdCardValid = false;
                }
                updateButtonState();
            }
        });
        
        // التحقق الفوري من كلمة المرور
        etPassword.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {}
            @Override
            public void afterTextChanged(Editable s) {
                String password = s.toString();
                StringBuilder errors = new StringBuilder();
                
                if (password.length() < 8) {
                    errors.append("8 أحرف على الأقل، ");
                }
                if (!password.matches(".*[A-Z].*")) {
                    errors.append("حرف كبير، ");
                }
                if (!password.matches(".*[0-9].*")) {
                    errors.append("رقم، ");
                }
                if (!password.matches(".*[!@#$%^&*].*")) {
                    errors.append("رمز خاص، ");
                }
                
                if (errors.length() > 0) {
                    String errorMsg = errors.substring(0, errors.length() - 2);
                    tilPassword.setError("مطلوب: " + errorMsg);
                    isPasswordValid = false;
                } else {
                    tilPassword.setError(null);
                    tilPassword.setHelperText("✓ كلمة مرور قوية");
                    isPasswordValid = true;
                }
                updateButtonState();
            }
        });
    }
    
    private void updateButtonState() {
        boolean allValid = isNameValid && isEmailValid && isPhoneValid && isIdCardValid && isPasswordValid;
        btnRegister.setEnabled(allValid);
        btnRegister.setAlpha(allValid ? 1.0f : 0.5f);
    }
    
    private boolean validateAllFields() {
        return isNameValid && isEmailValid && isPhoneValid && isIdCardValid && isPasswordValid;
    }

    private void performRegister(String name, String email, String phone, String idCard, String password) {
        btnRegister.setEnabled(false);
        btnRegister.setText("جاري التسجيل...");
        
        RegisterRequest request = new RegisterRequest(name, email, phone, password, idCard);
        RetrofitClient.getApiService().register(request).enqueue(new Callback<RegisterResponse>() {
            @Override
            public void onResponse(Call<RegisterResponse> call, Response<RegisterResponse> response) {
                btnRegister.setEnabled(true);
                btnRegister.setText("إنشاء حساب");
                
                if (response.isSuccessful() && response.body() != null) {
                    RegisterResponse res = response.body();
                    if (res.isSuccess()) {
                        Toast.makeText(RegisterActivity.this, res.getMessage(), Toast.LENGTH_LONG).show();
                        Intent intent = new Intent(RegisterActivity.this, OtpActivity.class);
                        intent.putExtra("CUSTOMER_ID", res.getCustomerId());
                        startActivity(intent);
                        finish();
                    } else {
                        Toast.makeText(RegisterActivity.this, res.getMessage(), Toast.LENGTH_SHORT).show();
                    }
                } else {
                    try {
                        String errorBody = response.errorBody() != null ? response.errorBody().string() : "";
                        org.json.JSONObject jsonObject = new org.json.JSONObject(errorBody);
                        String message = jsonObject.optString("message", "فشل إنشاء الحساب");
                        Toast.makeText(RegisterActivity.this, message, Toast.LENGTH_LONG).show();
                    } catch (Exception e) {
                        Toast.makeText(RegisterActivity.this, "فشل إنشاء الحساب", Toast.LENGTH_SHORT).show();
                    }
                }
            }

            @Override
            public void onFailure(Call<RegisterResponse> call, Throwable t) {
                btnRegister.setEnabled(true);
                btnRegister.setText("إنشاء حساب");
                Toast.makeText(RegisterActivity.this, "خطأ في الاتصال: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }
}
