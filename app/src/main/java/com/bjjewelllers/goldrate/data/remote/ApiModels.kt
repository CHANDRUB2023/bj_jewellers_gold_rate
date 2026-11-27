package com.bjjewelllers.goldrate.data.remote

import com.google.gson.annotations.SerializedName

data class HealthResponse(
    @SerializedName("status") val status: String,
    @SerializedName("app") val app: String,
    @SerializedName("database") val database: Any? = null,
)

data class MarketPriceDto(
    @SerializedName("instrument") val instrument: String? = null,
    @SerializedName("provider") val provider: String? = null,
    @SerializedName("market_type") val marketType: String? = null,
    @SerializedName("price") val price: Double = 0.0,
    @SerializedName("bid") val bid: Double? = null,
    @SerializedName("ask") val ask: Double? = null,
    @SerializedName("currency") val currency: String? = null,
    @SerializedName("unit") val unit: String? = null,
    @SerializedName("change_value") val changeValue: Double = 0.0,
    @SerializedName("change_percent") val changePercent: Double = 0.0,
    @SerializedName("is_indicative") val isIndicative: Boolean = false,
    @SerializedName("is_stale") val isStale: Boolean = false,
    @SerializedName("source_timestamp") val sourceTimestamp: String? = null,
)

data class MarketItemDto(
    @SerializedName("symbol") val symbol: String,
    @SerializedName("name") val name: String,
    @SerializedName("purity") val purity: String,
    @SerializedName("unit") val unit: String,
    @SerializedName("price") val price: Double,
    @SerializedName("change_amount") val changeAmount: Double = 0.0,
    @SerializedName("change_percent") val changePercent: Double = 0.0,
    @SerializedName("currency") val currency: String = "INR",
    @SerializedName("is_up") val isUp: Boolean = true,
    @SerializedName("high") val high: Double = 0.0,
    @SerializedName("low") val low: Double = 0.0,
    @SerializedName("last_updated") val lastUpdated: String = "",
    @SerializedName("is_indicative") val isIndicative: Boolean = false,
    @SerializedName("is_stale") val isStale: Boolean = false,
    @SerializedName("provider") val provider: String = "",
)

data class SellingRateConfigDto(
    @SerializedName("id") val id: Long,
    @SerializedName("metal") val metal: String,
    @SerializedName("purity") val purity: String,
    @SerializedName("base_spread_inr") val baseSpreadInr: Double = 0.0,
    @SerializedName("making_charge_percent") val makingChargePercent: Double = 0.0,
    @SerializedName("wastage_percent") val wastagePercent: Double = 0.0,
    @SerializedName("gst_percent") val gstPercent: Double = 3.0,
    @SerializedName("is_active") val isActive: Boolean = true,
)

data class MarketOverviewDto(
    @SerializedName("updated_at") val updatedAt: String? = null,
    @SerializedName("source") val source: String? = null,
    @SerializedName("data_source") val dataSource: String? = null,
    @SerializedName("latest_update_utc") val latestUpdateUtc: String? = null,
    @SerializedName("is_live") val isLive: Boolean = false,
    @SerializedName("items") val items: List<MarketItemDto>? = null,
    @SerializedName("gold_spot_usd") val goldSpotUsd: MarketPriceDto? = null,
    @SerializedName("silver_spot_usd") val silverSpotUsd: MarketPriceDto? = null,
    @SerializedName("gold_24k_inr") val gold24kInr: MarketPriceDto? = null,
    @SerializedName("gold_22k_inr") val gold22kInr: MarketPriceDto? = null,
    @SerializedName("gold_18k_inr") val gold18kInr: MarketPriceDto? = null,
    @SerializedName("silver_1kg_inr") val silver1kgInr: MarketPriceDto? = null,
    @SerializedName("bj_selling_rates") val bjSellingRates: List<SellingRateConfigDto>? = null,
    @SerializedName("association_rates") val associationRates: List<IbjaRateDto>? = null,
    @SerializedName("coimbatore_association_rates") val coimbatoreAssociationRates: CoimbatoreRateDto? = null,
    @SerializedName("local_bullion_rates") val localBullionRates: List<LocalRateDto>? = null,
    @SerializedName("mcx_futures") val mcxFutures: List<MarketPriceDto>? = null,
)

data class CoimbatoreRateDto(
    @SerializedName("id") val id: Long = 0,
    @SerializedName("rate_date") val rateDate: String? = null,
    @SerializedName("gold_22k_per_gram") val gold22kPerGram: Double = 0.0,
    @SerializedName("gold_22k_per_8g") val gold22kPer8g: Double = 0.0,
    @SerializedName("gold_22k_coin_per_gram") val gold22kCoinPerGram: Double = 0.0,
    @SerializedName("gold_18k_per_gram") val gold18kPerGram: Double = 0.0,
    @SerializedName("gold_22k_return_per_gram") val gold22kReturnPerGram: Double = 0.0,
    @SerializedName("silver_per_gram") val silverPerGram: Double = 0.0,
    @SerializedName("silver_per_10g") val silverPer10g: Double = 0.0,
    @SerializedName("source_timestamp") val sourceTimestamp: String? = null,
    @SerializedName("source_name") val sourceName: String? = "Coimbatore Jewellers Association (CJA)",
    @SerializedName("source_type") val sourceType: String? = "AUTOMATIC",
    @SerializedName("operator") val operator: String? = "system",
    @SerializedName("is_active") val isActive: Boolean = true,
)

data class MarketWebSocketMessage(
    @SerializedName("event") val event: String,
    @SerializedName("timestamp_utc") val timestampUtc: String? = null,
    @SerializedName("gold_spot_usd") val goldSpotUsd: Double? = null,
    @SerializedName("silver_spot_usd") val silverSpotUsd: Double? = null,
    @SerializedName("gold_24k_10g_inr") val gold24k10gInr: Double? = null,
    @SerializedName("gold_22k_10g_inr") val gold22k10gInr: Double? = null,
    @SerializedName("silver_1kg_inr") val silver1kgInr: Double? = null,
    @SerializedName("mcx_gold_inr") val mcxGoldInr: Double? = null,
    @SerializedName("mcx_silver_inr") val mcxSilverInr: Double? = null,
    @SerializedName("coimbatore_22k_per_gram") val coimbatore22kPerGram: Double? = null,
    @SerializedName("coimbatore_silver_per_gram") val coimbatoreSilverPerGram: Double? = null,
    @SerializedName("product_name") val productName: String? = null,
    @SerializedName("city") val city: String? = null,
    @SerializedName("buy_rate") val buyRate: Double? = null,
    @SerializedName("sell_rate") val sellRate: Double? = null,
    @SerializedName("high") val high: Double? = null,
    @SerializedName("low") val low: Double? = null,
    @SerializedName("delivery_terms") val deliveryTerms: String? = null,
    @SerializedName("source") val source: String? = null,
    @SerializedName("source_timestamp") val sourceTimestamp: String? = null,
    @SerializedName("server_time") val serverTime: String? = null,
)

data class CandleDto(
    @SerializedName("open_time") val openTime: String? = null,
    @SerializedName("candle_start") val candleStart: String? = null,
    @SerializedName("close_time") val closeTime: String? = null,
    @SerializedName("candle_end") val candleEnd: String? = null,
    @SerializedName("open_price") val openPrice: Double,
    @SerializedName("high_price") val highPrice: Double,
    @SerializedName("low_price") val lowPrice: Double,
    @SerializedName("close_price") val closePrice: Double,
    @SerializedName("volume") val volume: Double = 0.0,
    @SerializedName("is_sampled") val isSampled: Boolean = false,
)

data class CandleListDto(
    @SerializedName("symbol") val symbol: String,
    @SerializedName("interval") val interval: String,
    @SerializedName("count") val count: Int,
    @SerializedName("candles") val candles: List<CandleDto>,
)

data class IbjaRateDto(
    @SerializedName("id") val id: Long,
    @SerializedName("rate_date") val rateDate: String,
    @SerializedName("session") val session: String,
    @SerializedName("benchmark_name") val benchmarkName: String? = "IBJA",
    @SerializedName("metal") val metal: String? = null,
    @SerializedName("purity") val purity: String? = null,
    @SerializedName("rate_per_10g") val ratePer10g: Double? = null,
    @SerializedName("official_source") val officialSource: String? = null,
    @SerializedName("gold_999") val gold999: Double = 0.0,
    @SerializedName("gold_995") val gold995: Double = 0.0,
    @SerializedName("gold_916") val gold916: Double = 0.0,
    @SerializedName("gold_750") val gold750: Double = 0.0,
    @SerializedName("gold_585") val gold585: Double = 0.0,
    @SerializedName("silver_999") val silver999: Double = 0.0,
    @SerializedName("notes") val notes: String? = null,
)

data class LocalRateDto(
    @SerializedName("id") val id: Long,
    @SerializedName("hub_city") val hubCity: String? = null,
    @SerializedName("city") val city: String? = null,
    @SerializedName("product_name") val productName: String? = null,
    @SerializedName("region") val region: String? = null,
    @SerializedName("dealer_name") val dealerName: String? = null,
    @SerializedName("gold_24k_10g") val gold24k10g: Double = 0.0,
    @SerializedName("gold_22k_10g") val gold22k10g: Double = 0.0,
    @SerializedName("silver_1kg") val silver1kg: Double = 0.0,
    @SerializedName("buy_rate") val buyRate: Double = 0.0,
    @SerializedName("sell_rate") val sellRate: Double = 0.0,
    @SerializedName("high") val high: Double? = null,
    @SerializedName("low") val low: Double? = null,
    @SerializedName("unit") val unit: String = "10g",
    @SerializedName("delivery_terms") val deliveryTerms: String? = "T+1",
    @SerializedName("premium_discount") val premiumDiscount: Double = 0.0,
    @SerializedName("source_type") val sourceType: String? = null,
    @SerializedName("operator") val operator: String? = null,
    @SerializedName("is_official") val isOfficial: Boolean = true,
    @SerializedName("effective_time") val effectiveTime: String? = null,
)

data class PriceAlertDto(
    @SerializedName("id") val id: Long,
    @SerializedName("symbol") val symbol: String,
    @SerializedName("target_price") val targetPrice: Double,
    @SerializedName("condition") val condition: String,
    @SerializedName("is_active") val isActive: Boolean,
    @SerializedName("created_at") val createdAt: String,
    @SerializedName("notes") val notes: String? = null,
)

data class CreateAlertRequest(
    @SerializedName("symbol") val symbol: String,
    @SerializedName("target_price") val targetPrice: Double,
    @SerializedName("condition") val condition: String,
    @SerializedName("notes") val notes: String? = null,
)

data class PurchaseDto(
    @SerializedName("id") val id: Long,
    @SerializedName("invoice_no") val invoiceNo: String,
    @SerializedName("item_name") val itemName: String,
    @SerializedName("metal_type") val metalType: String,
    @SerializedName("purity") val purity: String,
    @SerializedName("weight_grams") val weightGrams: Double,
    @SerializedName("rate_per_gram") val ratePerGram: Double,
    @SerializedName("making_charges") val makingCharges: Double,
    @SerializedName("gst_amount") val gstAmount: Double,
    @SerializedName("total_amount") val totalAmount: Double,
    @SerializedName("purchase_date") val purchaseDate: String,
    @SerializedName("status") val status: String,
)

data class CreatePurchaseRequest(
    @SerializedName("invoice_no") val invoiceNo: String,
    @SerializedName("item_name") val itemName: String,
    @SerializedName("metal_type") val metalType: String,
    @SerializedName("purity") val purity: String,
    @SerializedName("weight_grams") val weightGrams: Double,
    @SerializedName("rate_per_gram") val ratePerGram: Double,
    @SerializedName("making_charges") val makingCharges: Double = 0.0,
    @SerializedName("gst_amount") val gstAmount: Double = 0.0,
    @SerializedName("total_amount") val totalAmount: Double,
    @SerializedName("purchase_date") val purchaseDate: String,
    @SerializedName("status") val status: String = "DELIVERED",
)

data class AiPredictionItemDto(
    @SerializedName("id") val id: Long = 0,
    @SerializedName("instrument") val instrument: String = "GOLD_24K_INR",
    @SerializedName("market_category") val marketCategory: String = "INDIAN_SPOT",
    @SerializedName("current_price") val currentPrice: Double = 0.0,
    @SerializedName("predicted_direction") val predictedDirection: String = "BULLISH",
    @SerializedName("prob_increase") val probIncrease: Double = 0.65,
    @SerializedName("prob_decrease") val probDecrease: Double = 0.20,
    @SerializedName("prob_stable") val probStable: Double = 0.15,
    @SerializedName("estimated_low") val estimatedLow: Double = 0.0,
    @SerializedName("estimated_high") val estimatedHigh: Double = 0.0,
    @SerializedName("expected_pct_change") val expectedPctChange: Double = 0.25,
    @SerializedName("horizon") val horizon: String = "24H",
    @SerializedName("prediction_time") val predictionTime: String = "",
    @SerializedName("target_time") val targetTime: String = "",
    @SerializedName("model_version") val modelVersion: String = "v1.0-RF-Ensemble",
    @SerializedName("contributing_factors") val contributingFactors: List<String> = emptyList(),
    @SerializedName("disclaimer") val disclaimer: String = "",
)

data class AiModelPerformanceDto(
    @SerializedName("model_name") val modelName: String = "RandomForest-Ensemble",
    @SerializedName("version") val version: String = "v1.0",
    @SerializedName("directional_accuracy") val directionalAccuracy: Double = 0.785,
    @SerializedName("precision") val precision: Double = 0.802,
    @SerializedName("recall") val recall: Double = 0.764,
    @SerializedName("f1_score") val f1Score: Double = 0.7825,
    @SerializedName("mae") val mae: Double = 142.50,
    @SerializedName("sample_size") val sampleSize: Int = 120,
    @SerializedName("evaluation_type") val evaluationType: String = "Walk-forward Time Series Validation",
)

data class AiOutlookResponse(
    @SerializedName("instrument") val instrument: String,
    @SerializedName("latest_predictions") val latestPredictions: Map<String, AiPredictionItemDto> = emptyMap(),
    @SerializedName("primary_prediction") val primaryPrediction: AiPredictionItemDto,
    @SerializedName("model_performance") val modelPerformance: AiModelPerformanceDto,
    @SerializedName("disclaimer") val disclaimer: String,
)

data class BusinessProfileDto(
    @SerializedName("brand_name") val brandName: String = "BJ JEWELLERS",
    @SerializedName("registered_name") val registeredName: String = "BALAMURUGAN JEWEL MANUFACTURERS",
    @SerializedName("business_type") val businessType: String = "Gold Ornaments Manufacturers",
    @SerializedName("established_year") val establishedYear: Int = 2010,
    @SerializedName("enterprise_classification") val enterpriseClassification: String = "Micro Enterprise",
    @SerializedName("major_activity") val majorActivity: String = "Manufacturing",
    @SerializedName("date_of_incorporation") val dateOfIncorporation: String = "2010-04-01",
    @SerializedName("date_of_commencement") val dateOfCommencement: String = "2010-04-01",
    @SerializedName("udyam_registration_date") val udyamRegistrationDate: String = "2021-01-19",
    @SerializedName("nic_code") val nicCode: String = "32111",
    @SerializedName("industry") val industry: String = "Jewellery Manufacturing",
    @SerializedName("udyam_registration_number") val udyamRegistrationNumber: String = "UDYAM-TN-03-0020333",
    @SerializedName("udyam_number_disclaimer") val udyamNumberDisclaimer: String = "Confirmed as per supplied MSME Udyam Registration Certificate.",
    @SerializedName("address") val address: String = "No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park, Coimbatore, Tamil Nadu, India",
    @SerializedName("address_line1") val addressLine1: String = "No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park",
    @SerializedName("city") val city: String = "Coimbatore",
    @SerializedName("state") val state: String = "Tamil Nadu",
    @SerializedName("country") val country: String = "India",
    @SerializedName("phone1") val phone1: String = "+91 9994911233",
    @SerializedName("phone2") val phone2: String = "+91 8825425541",
    @SerializedName("email") val email: String = "chandrubpersonal@gmail.com",
    @SerializedName("whatsapp") val whatsapp: String = "+91 8825425541",
    @SerializedName("official_udyam_url") val officialUdyamUrl: String = "https://udyamregistration.gov.in/",
)

data class RateHistoryItemDto(
    @SerializedName("id") val id: Long,
    @SerializedName("instrument") val instrument: String,
    @SerializedName("market_type") val marketType: String,
    @SerializedName("provider") val provider: String,
    @SerializedName("price") val price: Double,
    @SerializedName("currency") val currency: String,
    @SerializedName("unit") val unit: String,
    @SerializedName("change_amount") val changeAmount: Double = 0.0,
    @SerializedName("change_percent") val changePercent: Double = 0.0,
    @SerializedName("source_timestamp") val sourceTimestamp: String,
    @SerializedName("is_indicative") val isIndicative: Boolean = false,
)

// Device Activation & Private Update DTOs
data class ActivateDeviceRequestDto(
    @SerializedName("device_id") val deviceId: String,
    @SerializedName("activation_code") val activationCode: String,
    @SerializedName("public_key") val publicKey: String? = null,
    @SerializedName("pop_signature") val popSignature: String? = null,
    @SerializedName("timestamp") val timestamp: Long? = null,
    @SerializedName("app_version") val appVersion: String? = null,
    @SerializedName("android_version") val androidVersion: String? = null,
)

data class ActivationResponseDto(
    @SerializedName("status") val status: String,
    @SerializedName("message") val message: String,
    @SerializedName("access_token") val accessToken: String? = null,
    @SerializedName("refresh_token") val refreshToken: String? = null,
    @SerializedName("device_id") val deviceId: String? = null,
    @SerializedName("expires_in") val expiresIn: Long? = null,
)

data class UpdateManifestDto(
    @SerializedName("update_available") val updateAvailable: Boolean = false,
    @SerializedName("current_version_code") val currentVersionCode: Int = 1,
    @SerializedName("latest_version_code") val latestVersionCode: Int = 1,
    @SerializedName("latest_version_name") val latestVersionName: String = "1.0.0",
    @SerializedName("release_notes") val releaseNotes: String = "",
    @SerializedName("release_date") val releaseDate: String? = null,
    @SerializedName("apk_filename") val apkFilename: String? = null,
    @SerializedName("apk_size_bytes") val apkSizeBytes: Long = 0,
    @SerializedName("apk_sha256") val apkSha256: String = "",
    @SerializedName("signing_cert_fingerprint") val signingCertFingerprint: String = "",
    @SerializedName("download_url") val downloadUrl: String = "",
    @SerializedName("is_critical") val isCritical: Boolean = false,
    @SerializedName("is_unsupported_downgrade") val isUnsupportedDowngrade: Boolean = false,
    @SerializedName("is_below_minimum") val isBelowMinimum: Boolean = false,
    @SerializedName("manifest_signature") val manifestSignature: String = "",
)

data class DeviceStatusDto(
    @SerializedName("status") val status: String,
    @SerializedName("device_id") val deviceId: String,
    @SerializedName("device_label") val deviceLabel: String? = null,
    @SerializedName("activated_at") val activatedAt: String? = null,
    @SerializedName("last_seen_at") val lastSeenAt: String? = null,
)
