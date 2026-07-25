package com.hotel.guestapp;

import android.content.Context;
import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import com.google.android.material.textfield.TextInputEditText;
import com.hotel.guestapp.models.BankInfoResponse;
import com.hotel.guestapp.models.BankPayRequest;
import com.hotel.guestapp.models.BankPayResponse;
import com.hotel.guestapp.network.RetrofitClient;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class PaymentActivity extends AppCompatActivity {

    private TextInputEditText etCardNumber, etHolderName, etAmount, etOtp;
    private TextView tvCardNumDisplay, tvCardNameDisplay;
    private Button btnPayNow, btnConfirm;
    private LinearLayout llOtpSection;
    
    private String bookingNumber;
    private int pendingPaymentId = -1;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_payment);

        bookingNumber = getIntent().getStringExtra("BOOKING_NUMBER");
        double initialAmount = getIntent().getDoubleExtra("AMOUNT", 0.0);

        etCardNumber = findViewById(R.id.etCardNumber);
        etHolderName = findViewById(R.id.etCardHolderName);
        etAmount = findViewById(R.id.etPayAmount);
        etOtp = findViewById(R.id.etPaymentOtp);
        
        tvCardNumDisplay = findViewById(R.id.tvCardDisplayNumber);
        tvCardNameDisplay = findViewById(R.id.tvCardDisplayName);
        
        btnPayNow = findViewById(R.id.btnPayNow);
        btnConfirm = findViewById(R.id.btnConfirmBankPay);
        llOtpSection = findViewById(R.id.llOtpSection);

        etAmount.setText(String.format("%.0f", initialAmount));
        btnPayNow.setText("دفع مبلغ ( " + String.format("%.0f", initialAmount) + " ريال )");

        // التحقق التلقائي من رقم البطاقة
        etCardNumber.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {}

            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {
                String num = s.toString();
                tvCardNumDisplay.setText(num.isEmpty() ? "**** **** **** ****" : formatCardNumber(num));
                if (num.length() == 16) {
                    fetchAccountInfo(num);
                } else {
                    etHolderName.setText("");
                    tvCardNameDisplay.setText("HOLDER NAME");
                }
            }

            @Override
            public void afterTextChanged(Editable s) {}
        });

        btnPayNow.setOnClickListener(v -> initiatePayment());
        btnConfirm.setOnClickListener(v -> confirmPayment());
    }

    private String formatCardNumber(String s) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            if (i > 0 && i % 4 == 0) sb.append(" ");
            sb.append(s.charAt(i));
        }
        return sb.toString();
    }

    private void fetchAccountInfo(String cardNumber) {
        RetrofitClient.getApiService().getBankAccountInfo(cardNumber).enqueue(new Callback<BankInfoResponse>() {
            @Override
            public void onResponse(Call<BankInfoResponse> call, Response<BankInfoResponse> response) {
                if (response.isSuccessful() && response.body() != null && response.body().isSuccess()) {
                    String name = response.body().getHolderName();
                    etHolderName.setText(name);
                    tvCardNameDisplay.setText(name);
                } else {
                    etHolderName.setText("حساب غير معروف");
                    tvCardNameDisplay.setText("UNKNOWN");
                }
            }
            @Override
            public void onFailure(Call<BankInfoResponse> call, Throwable t) {}
        });
    }

    private String normalizeDigits(String input) {
        return input.replace('٠','0').replace('١','1').replace('٢','2').replace('٣','3')
                .replace('٤','4').replace('٥','5').replace('٦','6').replace('٧','7')
                .replace('٨','8').replace('٩','9');
    }

    private void initiatePayment() {
        String cardNum = normalizeDigits(etCardNumber.getText().toString().trim());
        String amountStr = normalizeDigits(etAmount.getText().toString().trim());
        
        if (cardNum.length() < 16 || amountStr.isEmpty()) {
            Toast.makeText(this, "يرجى إكمال البيانات", Toast.LENGTH_SHORT).show();
            return;
        }

        double val = Double.parseDouble(amountStr);
        BankPayRequest req = new BankPayRequest(cardNum, val, bookingNumber);
        String token = getSharedPreferences("HotelPrefs", Context.MODE_PRIVATE).getString("TOKEN", "");

        RetrofitClient.getApiService().bankPayInitiate("Bearer " + token, req).enqueue(new Callback<BankPayResponse>() {
            @Override
            public void onResponse(Call<BankPayResponse> call, Response<BankPayResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    BankPayResponse res = response.body();
                    if (res.isSuccess()) {
                        pendingPaymentId = res.getPendingId();
                        Toast.makeText(PaymentActivity.this, res.getMessage(), Toast.LENGTH_LONG).show();
                        llOtpSection.setVisibility(View.VISIBLE);
                        btnPayNow.setEnabled(false);
                        etCardNumber.setEnabled(false);
                        etAmount.setEnabled(false);
                    } else {
                        Toast.makeText(PaymentActivity.this, res.getMessage(), Toast.LENGTH_SHORT).show();
                    }
                } else {
                    Toast.makeText(PaymentActivity.this, "فشل بدء الدفع. تحقق من رقم البطاقة والرصيد.", Toast.LENGTH_LONG).show();
                }
            }
            @Override
            public void onFailure(Call<BankPayResponse> call, Throwable t) {
                Toast.makeText(PaymentActivity.this, "فشل الاتصال", Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void confirmPayment() {
        String code = normalizeDigits(etOtp.getText().toString().trim());
        if (code.length() != 6) {
            Toast.makeText(this, "أدخل رمز OTP صحيح", Toast.LENGTH_SHORT).show();
            return;
        }

        BankPayRequest req = new BankPayRequest(pendingPaymentId, code);
        String token = getSharedPreferences("HotelPrefs", Context.MODE_PRIVATE).getString("TOKEN", "");

        RetrofitClient.getApiService().bankPayConfirm("Bearer " + token, req).enqueue(new Callback<BankPayResponse>() {
            @Override
            public void onResponse(Call<BankPayResponse> call, Response<BankPayResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    if (response.body().isSuccess()) {
                        Toast.makeText(PaymentActivity.this, "✅ تم الدفع بنجاح وإرسال الفاتورة لإيميلك", Toast.LENGTH_LONG).show();
                        setResult(RESULT_OK); // إشارة للنشاط السابق بنجاح الدفع
                        finish();
                    } else {
                        Toast.makeText(PaymentActivity.this, "فشل: " + response.body().getMessage(), Toast.LENGTH_SHORT).show();
                    }
                } else {
                    Toast.makeText(PaymentActivity.this, "خطأ في التحقق من الرمز البنكي. تأكد من الكود الصحيح.", Toast.LENGTH_LONG).show();
                }
            }

            @Override
            public void onFailure(Call<BankPayResponse> call, Throwable t) {
                Toast.makeText(PaymentActivity.this, "خطأ في الشبكة: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }
}
