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

    private const val PREFS_NAME = "bj_network_settings"
    private const val KEY_SERVER_BASE_URL = "server_base_url"
    private val DEFAULT_BASE_URL = com.bjjewelllers.goldrate.BuildConfig.BASE_URL

    private var currentBaseUrl: String = DEFAULT_BASE_URL
    private var appContext: Context? = null

    fun init(context: Context) {
        appContext = context.applicationContext
        DeviceAuthManager.init(context)

        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val savedUrl = prefs.getString(KEY_SERVER_BASE_URL, null)
        if (!savedUrl.isNullOrBlank()) {
            if (!com.bjjewelllers.goldrate.BuildConfig.DEBUG && (savedUrl.contains("localhost") || savedUrl.contains("192.168.") || savedUrl.contains("10.0.2.2") || savedUrl.startsWith("http://"))) {
                // In production release builds, ignore legacy local debug URLs and point to Render HTTPS production backend
                prefs.edit().remove(KEY_SERVER_BASE_URL).apply()
                currentBaseUrl = DEFAULT_BASE_URL
            } else {
                val clean = if (savedUrl.endsWith("/")) savedUrl else "$savedUrl/"
                currentBaseUrl = clean
            }
        } else {
            currentBaseUrl = DEFAULT_BASE_URL
        }
        retrofitInstance = buildRetrofit(currentBaseUrl)
        apiService = retrofitInstance.create(BjMarketApiService::class.java)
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
        val cleanUrl = if (newUrl.endsWith("/")) newUrl else "$newUrl/"
        currentBaseUrl = cleanUrl
        retrofitInstance = buildRetrofit(currentBaseUrl)
        apiService = retrofitInstance.create(BjMarketApiService::class.java)

        appContext?.let { ctx ->
            val prefs = ctx.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            prefs.edit().putString(KEY_SERVER_BASE_URL, cleanUrl).apply()
        }
    }

    fun getBaseUrl(): String = currentBaseUrl
}
