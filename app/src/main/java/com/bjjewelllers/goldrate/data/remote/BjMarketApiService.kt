package com.bjjewelllers.goldrate.data.remote

import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.PATCH
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

interface BjMarketApiService {

    @GET("health")
    suspend fun getHealth(): Response<HealthResponse>

    @GET("api/v1/markets/latest")
    suspend fun getLatestMarketOverview(): Response<MarketOverviewDto>

    @GET("api/v1/markets/{symbol}/history")
    suspend fun getMarketHistory(
        @Path("symbol") symbol: String,
        @Query("limit") limit: Int = 30,
    ): Response<List<MarketItemDto>>

    @GET("api/v1/candles")
    suspend fun getCandles(
        @Query("symbol") symbol: String = "GOLD_24K_INR",
        @Query("interval") interval: String = "1h",
        @Query("limit") limit: Int = 50,
    ): Response<CandleListDto>

    @GET("api/v1/ibja/latest")
    suspend fun getIbjaLatest(): Response<List<IbjaRateDto>>

    @GET("api/v1/markets/coimbatore")
    suspend fun getCoimbatoreRates(): Response<CoimbatoreRateDto>

    @GET("api/v1/local-rates")
    suspend fun getLocalRates(): Response<List<LocalRateDto>>

    @GET("api/v1/alerts")
    suspend fun getAlerts(): Response<List<PriceAlertDto>>

    @POST("api/v1/alerts")
    suspend fun createAlert(
        @Body request: CreateAlertRequest,
    ): Response<PriceAlertDto>

    @PATCH("api/v1/alerts/{id}")
    suspend fun toggleAlert(
        @Path("id") alertId: Long,
        @Query("is_active") isActive: Boolean,
    ): Response<PriceAlertDto>

    @GET("api/v1/purchases")
    suspend fun getPurchases(): Response<List<PurchaseDto>>

    @POST("api/v1/purchases")
    suspend fun createPurchase(
        @Body request: CreatePurchaseRequest,
    ): Response<PurchaseDto>

    @GET("api/v1/ai/outlook")
    suspend fun getAiMarketOutlook(
        @Query("instrument") instrument: String = "GOLD_24K_INR",
    ): Response<AiOutlookResponse>

    @GET("api/v1/business/profile")
    suspend fun getBusinessProfile(): Response<BusinessProfileDto>

    @GET("api/v1/rates/history")
    suspend fun getRatesHistory(
        @Query("instrument") instrument: String? = null,
        @Query("category") category: String? = null,
        @Query("limit") limit: Int = 50,
    ): Response<List<RateHistoryItemDto>>

    @POST("api/v1/auth/activate")
    suspend fun activateDevice(
        @Body request: ActivateDeviceRequestDto,
    ): Response<ActivationResponseDto>

    @GET("api/v1/app/check-update")
    suspend fun checkUpdate(
        @Query("current_version_code") currentVersionCode: Int,
    ): Response<UpdateManifestDto>

    @GET("api/v1/auth/status")
    suspend fun checkDeviceStatus(): Response<DeviceStatusDto>
}
