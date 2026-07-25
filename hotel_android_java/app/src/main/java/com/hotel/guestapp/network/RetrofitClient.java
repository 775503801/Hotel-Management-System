package com.hotel.guestapp.network;

import okhttp3.OkHttpClient;
import okhttp3.logging.HttpLoggingInterceptor;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

import java.util.concurrent.TimeUnit;

public class RetrofitClient {
    private static Retrofit retrofit = null;

    public static ApiService getApiService() {
        if (retrofit == null) {
            // إعداد Logging Interceptor
            HttpLoggingInterceptor interceptor = new HttpLoggingInterceptor();
            interceptor.setLevel(HttpLoggingInterceptor.Level.BODY);

            // إعداد OkHttpClient مع الأمن و timeouts
            OkHttpClient client = new OkHttpClient.Builder()
                    .addInterceptor(interceptor)
                    .addInterceptor(chain -> {
                        // إضافة مفتاح الأمان لكل طلب تلقائياً
                        okhttp3.Request original = chain.request();
                        okhttp3.Request request = original.newBuilder()
                                .header(Config.API_KEY_HEADER, Config.API_KEY)
                                .method(original.method(), original.body())
                                .build();
                        return chain.proceed(request);
                    })
                    .connectTimeout(Config.CONNECTION_TIMEOUT, TimeUnit.SECONDS)
                    .readTimeout(Config.READ_TIMEOUT, TimeUnit.SECONDS)
                    .writeTimeout(Config.WRITE_TIMEOUT, TimeUnit.SECONDS)
                    .retryOnConnectionFailure(true)
                    .build();

            // إنشاء Retrofit instance
            retrofit = new Retrofit.Builder()
                    .baseUrl(Config.getBaseUrl())
                    .addConverterFactory(GsonConverterFactory.create())
                    .client(client)
                    .build();
        }
        return retrofit.create(ApiService.class);
    }

    // لإعادة إنشاء الاتصال عند تغيير URL الخادم
    public static void resetClient() {
        retrofit = null;
    }
}
