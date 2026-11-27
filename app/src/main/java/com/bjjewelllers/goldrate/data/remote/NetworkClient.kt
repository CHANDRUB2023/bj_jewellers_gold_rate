package com.bjjewelllers.goldrate.data.remote

import android.content.Context
import com.bjjewelllers.goldrate.data.local.DeviceAuthManager
import okhttp3.Interceptor
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object NetworkClient {

    private var currentBaseUrl: String = "http://localhost:8000/"
    private var appContext: Context? = null

    fun init(context: Context) {
        appContext = context.applicationContext
        DeviceAuthManager.init(context)
    }

    private val authInterceptor = Interceptor { chain ->
        val original = chain.request()
        val builder = original.newBuilder()

        appContext?.let { ctx ->
            val token = DeviceAuthManager.getAccessToken(ctx)
            val deviceId = DeviceAuthManager.getDeviceId(ctx)

            if (!token.isNullOrBlank()) {
                builder.header("Authorization", "Bearer $token")
            }
            builder.header("X-Device-ID", deviceId)
        }
        builder.header("User-Agent", "BJ-Jewellers-Android/1.0.0")

        val response = chain.proceed(builder.build())
        if (response.code == 403) {
            val bodyStr = response.peekBody(200).string()
            if (bodyStr.contains("revoked", ignoreCase = true)) {
                appContext?.let { ctx ->
                    DeviceAuthManager.markRevoked(ctx)
                }
            }
        }
        response
    }

    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BASIC
    }

    val httpClient: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .addInterceptor(authInterceptor)
            .addInterceptor(loggingInterceptor)
            .connectTimeout(10, TimeUnit.SECONDS)
            .readTimeout(15, TimeUnit.SECONDS)
            .writeTimeout(15, TimeUnit.SECONDS)
            .retryOnConnectionFailure(true)
            .build()
    }

    private var retrofitInstance: Retrofit = buildRetrofit(currentBaseUrl)
    var apiService: BjMarketApiService = retrofitInstance.create(BjMarketApiService::class.java)
        private set

    private fun buildRetrofit(url: String): Retrofit {
        return Retrofit.Builder()
            .baseUrl(if (url.endsWith("/")) url else "$url/")
            .client(httpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
    }

    fun setCustomBaseUrl(newUrl: String) {
        currentBaseUrl = newUrl
        retrofitInstance = buildRetrofit(currentBaseUrl)
        apiService = retrofitInstance.create(BjMarketApiService::class.java)
    }

    fun getBaseUrl(): String = currentBaseUrl
}
