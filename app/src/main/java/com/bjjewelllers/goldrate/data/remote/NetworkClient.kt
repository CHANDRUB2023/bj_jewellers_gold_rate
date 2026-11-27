package com.bjjewelllers.goldrate.data.remote

import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object NetworkClient {

    // Default base URL: With 'adb reverse tcp:8000 tcp:8000', localhost:8000 works seamlessly on both physical devices and emulators
    private var currentBaseUrl: String = "http://localhost:8000/"

    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BASIC
    }

    val httpClient: OkHttpClient by lazy {
        OkHttpClient.Builder()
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
