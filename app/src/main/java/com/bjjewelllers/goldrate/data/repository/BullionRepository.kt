package com.bjjewelllers.goldrate.data.repository

import android.util.Log
import com.bjjewelllers.goldrate.data.model.CityGoldRate
import com.bjjewelllers.goldrate.data.model.GlobalCommodity
import com.bjjewelllers.goldrate.data.model.GoldRateItem
import com.bjjewelllers.goldrate.data.model.PriceAlert
import com.bjjewelllers.goldrate.data.model.PriceDeltaDirection
import com.bjjewelllers.goldrate.data.model.PurchaseRecord
import com.bjjewelllers.goldrate.data.remote.BjWebSocketClient
import com.bjjewelllers.goldrate.data.remote.CandleDto
import com.bjjewelllers.goldrate.data.remote.CreateAlertRequest
import com.bjjewelllers.goldrate.data.remote.CreatePurchaseRequest
import com.bjjewelllers.goldrate.data.remote.MarketWebSocketMessage
import com.bjjewelllers.goldrate.data.remote.NetworkClient
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

object BullionRepository {

    private const val TAG = "BullionRepository"
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    // Initial baseline cache
    private val initialHomeRates = listOf(
        GoldRateItem("Gold 24K", "999 Purity", "10g", 118698.0, 0.0, 0.0, isUp = true, lastUpdated = "Offline Cache", isLive = false),
        GoldRateItem("Gold 22K", "916 Hallmark", "10g", 108807.0, 0.0, 0.0, isUp = true, lastUpdated = "Offline Cache", isLive = false),
        GoldRateItem("Gold 18K", "750 Jewellery", "10g", 89024.0, 0.0, 0.0, isUp = true, lastUpdated = "Offline Cache", isLive = false),
        GoldRateItem("Silver 999", "Fine Silver", "1kg", 135400.0, 0.0, 0.0, isUp = true, lastUpdated = "Offline Cache", isLive = false),
    )

    private val initialGlobalCommodities = listOf(
        GlobalCommodity("XAU/USD", "Spot Gold", 3660.80, 0.0, 0.0, 3675.0, 3655.0, isUp = true, lastUpdated = "Offline Cache", isLive = false),
        GlobalCommodity("XAG/USD", "Spot Silver", 43.69, 0.0, 0.0, 44.10, 43.40, isUp = true, lastUpdated = "Offline Cache", isLive = false),
        GlobalCommodity("XPT/USD", "Platinum", 1336.50, 0.0, 0.0, 1345.0, 1330.0, isUp = false, lastUpdated = "Offline Cache", isLive = false),
        GlobalCommodity("XPD/USD", "Palladium", 900.50, 0.0, 0.0, 915.0, 895.0, isUp = true, lastUpdated = "Offline Cache", isLive = false),
    )

    private val initialIndiaRates = listOf(
        CityGoldRate("Chennai", "South Hub", 118700.0, 108810.0, 0.0, isUp = true),
        CityGoldRate("Mumbai", "Bullion Center", 118680.0, 108790.0, 0.0, isUp = true),
        CityGoldRate("Delhi", "North Market", 118750.0, 108850.0, 0.0, isUp = true),
        CityGoldRate("Ahmedabad", "Gujarat Hub", 118660.0, 108770.0, 0.0, isUp = true),
        CityGoldRate("Kolkata", "East Region", 118690.0, 108800.0, 0.0, isUp = true),
        CityGoldRate("Hyderabad", "Telangana", 118710.0, 108820.0, 0.0, isUp = true),
        CityGoldRate("Bangalore", "Karnataka", 118700.0, 108810.0, 0.0, isUp = true),
    )

    private val initialTamilNaduRates = listOf(
        CityGoldRate("Chennai", "Metropolitan Capital", 118700.0, 108810.0, 0.0, isUp = true),
        CityGoldRate("Coimbatore", "Kongu Region", 118650.0, 108760.0, 0.0, isUp = true),
        CityGoldRate("Madurai", "South Hub", 118640.0, 108750.0, 0.0, isUp = true),
        CityGoldRate("Trichy", "Central TN", 118660.0, 108770.0, 0.0, isUp = true),
        CityGoldRate("Salem", "Steel & Silver City", 118630.0, 108740.0, 0.0, isUp = true),
        CityGoldRate("Tirunelveli", "Deep South", 118620.0, 108730.0, 0.0, isUp = true),
        CityGoldRate("Erode", "Turmeric City", 118645.0, 108755.0, 0.0, isUp = true),
        CityGoldRate("Vellore", "North TN", 118670.0, 108780.0, 0.0, isUp = true),
    )

    private val initialAlerts = listOf(
        PriceAlert("1", "Gold 24K (10g)", 120000.0, isAboveTrigger = true, isEnabled = true, createdAt = "Today"),
        PriceAlert("2", "Silver 999 (1kg)", 130000.0, isAboveTrigger = false, isEnabled = true, createdAt = "Yesterday"),
    )

    private val initialPurchases = listOf(
        PurchaseRecord("INV-2024-8841", "15 Oct 2024", "22K Gold Bangle (2 Sovereign)", 16.0, 149800.0, "Delivered"),
        PurchaseRecord("INV-2024-7620", "28 Aug 2024", "24K Fine Gold Coin (999)", 10.0, 98400.0, "Delivered"),
    )

    // Observable StateFlows
    private val _homeRates = MutableStateFlow(initialHomeRates)
    val homeRatesFlow: StateFlow<List<GoldRateItem>> = _homeRates.asStateFlow()

    private val _globalCommodities = MutableStateFlow(initialGlobalCommodities)
    val globalCommoditiesFlow: StateFlow<List<GlobalCommodity>> = _globalCommodities.asStateFlow()

    private val _indiaCityRates = MutableStateFlow(initialIndiaRates)
    val indiaCityRatesFlow: StateFlow<List<CityGoldRate>> = _indiaCityRates.asStateFlow()

    private val _tamilNaduRates = MutableStateFlow(initialTamilNaduRates)
    val tamilNaduRatesFlow: StateFlow<List<CityGoldRate>> = _tamilNaduRates.asStateFlow()

    private val _alerts = MutableStateFlow(initialAlerts)
    val alertsFlow: StateFlow<List<PriceAlert>> = _alerts.asStateFlow()

    private val _purchases = MutableStateFlow(initialPurchases)
    val purchasesFlow: StateFlow<List<PurchaseRecord>> = _purchases.asStateFlow()

    // Section A, B, D Observable StateFlows
    private val _sellingRateConfigs = MutableStateFlow<List<com.bjjewelllers.goldrate.data.remote.SellingRateConfigDto>>(emptyList())
    val sellingRateConfigsFlow: StateFlow<List<com.bjjewelllers.goldrate.data.remote.SellingRateConfigDto>> = _sellingRateConfigs.asStateFlow()

    private val _associationRates = MutableStateFlow<List<com.bjjewelllers.goldrate.data.remote.IbjaRateDto>>(emptyList())
    val associationRatesFlow: StateFlow<List<com.bjjewelllers.goldrate.data.remote.IbjaRateDto>> = _associationRates.asStateFlow()

    private val _coimbatoreRates = MutableStateFlow<com.bjjewelllers.goldrate.data.remote.CoimbatoreRateDto?>(null)
    val coimbatoreRatesFlow: StateFlow<com.bjjewelllers.goldrate.data.remote.CoimbatoreRateDto?> = _coimbatoreRates.asStateFlow()

    private val _localBullionRates = MutableStateFlow<List<com.bjjewelllers.goldrate.data.remote.LocalRateDto>>(emptyList())
    val localBullionRatesFlow: StateFlow<List<com.bjjewelllers.goldrate.data.remote.LocalRateDto>> = _localBullionRates.asStateFlow()

    private val _mcxFutures = MutableStateFlow<List<com.bjjewelllers.goldrate.data.remote.MarketPriceDto>>(emptyList())
    val mcxFuturesFlow: StateFlow<List<com.bjjewelllers.goldrate.data.remote.MarketPriceDto>> = _mcxFutures.asStateFlow()

    private val _aiOutlook = MutableStateFlow<com.bjjewelllers.goldrate.data.remote.AiOutlookResponse?>(null)
    val aiOutlookFlow: StateFlow<com.bjjewelllers.goldrate.data.remote.AiOutlookResponse?> = _aiOutlook.asStateFlow()

    private val _businessProfile = MutableStateFlow<com.bjjewelllers.goldrate.data.remote.BusinessProfileDto?>(null)
    val businessProfileFlow: StateFlow<com.bjjewelllers.goldrate.data.remote.BusinessProfileDto?> = _businessProfile.asStateFlow()

    private val _rateHistory = MutableStateFlow<List<com.bjjewelllers.goldrate.data.remote.RateHistoryItemDto>>(emptyList())
    val rateHistoryFlow: StateFlow<List<com.bjjewelllers.goldrate.data.remote.RateHistoryItemDto>> = _rateHistory.asStateFlow()

    private val _isBackendConnected = MutableStateFlow(false)
    val isBackendConnectedFlow: StateFlow<Boolean> = _isBackendConnected.asStateFlow()

    private val _lastUpdatedTime = MutableStateFlow("Connecting...")
    val lastUpdatedTimeFlow: StateFlow<String> = _lastUpdatedTime.asStateFlow()

    private var webSocketClient: BjWebSocketClient? = null

    init {
        initWebSocket()
        startPeriodicSync()
    }

    fun initWebSocket() {
        try {
            webSocketClient?.disconnect()
            webSocketClient = BjWebSocketClient(
                client = NetworkClient.httpClient,
                onMessageReceived = { msg ->
                    handleWebSocketMessage(msg)
                },
                onConnectionChanged = { connected ->
                    _isBackendConnected.value = connected
                    if (connected) {
                        _lastUpdatedTime.value = "Live WebSocket Connected"
                    }
                }
            )
            webSocketClient?.connect(NetworkClient.getBaseUrl())
        } catch (e: Exception) {
            Log.w(TAG, "Could not initialize WebSocket: ${e.message}")
        }
    }

    private fun handleWebSocketMessage(msg: MarketWebSocketMessage) {
        if (msg.event == "heartbeat" || msg.event == "pong") {
            _isBackendConnected.value = true
            return
        }

        val now = System.currentTimeMillis()
        val timeFmt = SimpleDateFormat("hh:mm:ss a", Locale.getDefault())
        val updatedFormatted = "Live: ${timeFmt.format(Date())}"
        _lastUpdatedTime.value = updatedFormatted
        _isBackendConnected.value = true

        val currentRates = _homeRates.value.toMutableList()

        msg.gold24k10gInr?.let { newPrice ->
            val idx = currentRates.indexOfFirst { it.title.contains("24K") }
            if (idx >= 0) {
                val old = currentRates[idx]
                val direction = if (newPrice > old.priceInr) PriceDeltaDirection.UP
                                else if (newPrice < old.priceInr) PriceDeltaDirection.DOWN
                                else PriceDeltaDirection.FLAT
                val diff = newPrice - old.priceInr
                val pct = if (old.priceInr > 0) (diff / old.priceInr) * 100.0 else 0.0
                currentRates[idx] = old.copy(
                    priceInr = newPrice,
                    changeAmount = if (direction != PriceDeltaDirection.FLAT) diff else old.changeAmount,
                    changePercent = if (direction != PriceDeltaDirection.FLAT) pct else old.changePercent,
                    isUp = newPrice >= old.priceInr,
                    deltaDirection = direction,
                    lastPriceChangeEpoch = if (direction != PriceDeltaDirection.FLAT) now else old.lastPriceChangeEpoch,
                    lastUpdated = updatedFormatted,
                    isLive = true
                )
            }
        }

        msg.gold22k10gInr?.let { newPrice ->
            val idx = currentRates.indexOfFirst { it.title.contains("22K") }
            if (idx >= 0) {
                val old = currentRates[idx]
                val direction = if (newPrice > old.priceInr) PriceDeltaDirection.UP
                                else if (newPrice < old.priceInr) PriceDeltaDirection.DOWN
                                else PriceDeltaDirection.FLAT
                val diff = newPrice - old.priceInr
                val pct = if (old.priceInr > 0) (diff / old.priceInr) * 100.0 else 0.0
                currentRates[idx] = old.copy(
                    priceInr = newPrice,
                    changeAmount = if (direction != PriceDeltaDirection.FLAT) diff else old.changeAmount,
                    changePercent = if (direction != PriceDeltaDirection.FLAT) pct else old.changePercent,
                    isUp = newPrice >= old.priceInr,
                    deltaDirection = direction,
                    lastPriceChangeEpoch = if (direction != PriceDeltaDirection.FLAT) now else old.lastPriceChangeEpoch,
                    lastUpdated = updatedFormatted,
                    isLive = true
                )
            }
        }

        _homeRates.value = currentRates

        msg.goldSpotUsd?.let { spotUsd ->
            val currentGlobals = _globalCommodities.value.toMutableList()
            val gIdx = currentGlobals.indexOfFirst { it.symbol == "XAU/USD" }
            if (gIdx >= 0) {
                val old = currentGlobals[gIdx]
                val direction = if (spotUsd > old.priceUsd) PriceDeltaDirection.UP
                                else if (spotUsd < old.priceUsd) PriceDeltaDirection.DOWN
                                else PriceDeltaDirection.FLAT
                currentGlobals[gIdx] = old.copy(
                    priceUsd = spotUsd,
                    isUp = spotUsd >= old.priceUsd,
                    deltaDirection = direction,
                    lastPriceChangeEpoch = if (direction != PriceDeltaDirection.FLAT) now else old.lastPriceChangeEpoch,
                    lastUpdated = updatedFormatted,
                    isLive = true
                )
                _globalCommodities.value = currentGlobals
            }
        }

        if (msg.mcxGoldInr != null || msg.mcxSilverInr != null) {
            val updatedMcx = _mcxFutures.value.toMutableList()
            msg.mcxGoldInr?.let { goldPrice ->
                val gIdx = updatedMcx.indexOfFirst { it.instrument == "MCX_GOLD" }
                if (gIdx >= 0) {
                    updatedMcx[gIdx] = updatedMcx[gIdx].copy(price = goldPrice, sourceTimestamp = msg.sourceTimestamp ?: updatedFormatted)
                }
            }
            msg.mcxSilverInr?.let { silvPrice ->
                val sIdx = updatedMcx.indexOfFirst { it.instrument == "MCX_SILVER" }
                if (sIdx >= 0) {
                    updatedMcx[sIdx] = updatedMcx[sIdx].copy(price = silvPrice, sourceTimestamp = msg.sourceTimestamp ?: updatedFormatted)
                }
            }
            if (updatedMcx.isNotEmpty()) {
                _mcxFutures.value = updatedMcx
            }
        }

        // Handle Coimbatore CJA WebSocket updates
        if (msg.event == "coimbatore_rate_update" || msg.coimbatore22kPerGram != null) {
            val curr = _coimbatoreRates.value ?: com.bjjewelllers.goldrate.data.remote.CoimbatoreRateDto()
            _coimbatoreRates.value = curr.copy(
                gold22kPerGram = msg.coimbatore22kPerGram ?: curr.gold22kPerGram,
                silverPerGram = msg.coimbatoreSilverPerGram ?: curr.silverPerGram,
                sourceTimestamp = msg.sourceTimestamp ?: updatedFormatted,
                sourceName = msg.source ?: curr.sourceName
            )
        }

        // Handle Physical Bullion Dealer WebSocket updates
        if (msg.event == "dealer_rate_update" || msg.productName != null) {
            val currentBullion = _localBullionRates.value.toMutableList()
            val pName = msg.productName ?: ""
            val idx = currentBullion.indexOfFirst { it.productName.equals(pName, ignoreCase = true) }
            if (idx >= 0) {
                val old = currentBullion[idx]
                currentBullion[idx] = old.copy(
                    buyRate = msg.buyRate ?: old.buyRate,
                    sellRate = msg.sellRate ?: old.sellRate,
                    high = msg.high ?: old.high,
                    low = msg.low ?: old.low,
                    deliveryTerms = msg.deliveryTerms ?: old.deliveryTerms,
                    effectiveTime = updatedFormatted
                )
                _localBullionRates.value = currentBullion
            }
        }
    }

    private fun startPeriodicSync() {
        scope.launch {
            while (isActive) {
                refreshAll()
                delay(30000) // Poll every 30s as HTTP fallback
            }
        }
    }

    fun setServerUrl(newUrl: String) {
        NetworkClient.setCustomBaseUrl(newUrl)
        initWebSocket()
        scope.launch { refreshAll() }
    }

    fun refreshAll() {
        scope.launch {
            refreshMarketOverview()
            refreshCoimbatoreRates()
            refreshLocalRates()
            refreshAiOutlook()
            refreshBusinessProfile()
            refreshRateHistory()
        }
    }

    suspend fun refreshCoimbatoreRates(): Boolean {
        return try {
            val response = NetworkClient.apiService.getCoimbatoreRates()
            if (response.isSuccessful && response.body() != null) {
                _coimbatoreRates.value = response.body()!!
                true
            } else {
                false
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error fetching Coimbatore rates: ${e.message}")
            false
        }
    }

    suspend fun refreshMarketOverview(): Boolean {
        return try {
            val response = NetworkClient.apiService.getLatestMarketOverview()
            if (response.isSuccessful && response.body() != null) {
                val data = response.body()!!
                val timeFmt = SimpleDateFormat("hh:mm:ss a", Locale.getDefault())
                val updatedFormatted = "Live: ${timeFmt.format(Date())}"
                _lastUpdatedTime.value = updatedFormatted
                _isBackendConnected.value = true

                val now = System.currentTimeMillis()
                val currentHome = _homeRates.value

                // If items list exists, use it
                val itemsList = data.items
                if (!itemsList.isNullOrEmpty()) {
                    val newHomeRates = mutableListOf<GoldRateItem>()
                    for (dto in itemsList) {
                        if (dto.currency == "INR") {
                            val oldMatch = currentHome.find { it.title.contains(dto.name.take(4)) }
                            val oldPrice = oldMatch?.priceInr ?: dto.price
                            val direction = if (dto.price > oldPrice) PriceDeltaDirection.UP
                                            else if (dto.price < oldPrice) PriceDeltaDirection.DOWN
                                            else PriceDeltaDirection.FLAT

                            newHomeRates.add(
                                GoldRateItem(
                                    title = dto.name,
                                    purity = dto.purity,
                                    unit = dto.unit,
                                    priceInr = dto.price,
                                    changeAmount = dto.changeAmount,
                                    changePercent = dto.changePercent,
                                    isUp = dto.isUp,
                                    highInr = dto.high,
                                    lowInr = dto.low,
                                    lastUpdated = updatedFormatted,
                                    isLive = !dto.isStale && !dto.isIndicative,
                                    deltaDirection = direction,
                                    lastPriceChangeEpoch = if (direction != PriceDeltaDirection.FLAT) now else (oldMatch?.lastPriceChangeEpoch ?: 0L),
                                )
                            )
                        }
                    }
                    if (newHomeRates.isNotEmpty()) {
                        _homeRates.value = newHomeRates
                    }

                    val newGlobals = mutableListOf<GlobalCommodity>()
                    for (dto in itemsList) {
                        if (dto.currency == "USD") {
                            newGlobals.add(
                                GlobalCommodity(
                                    symbol = dto.symbol,
                                    name = dto.name,
                                    priceUsd = dto.price,
                                    changeAmount = dto.changeAmount,
                                    changePercent = dto.changePercent,
                                    highUsd = dto.high,
                                    lowUsd = dto.low,
                                    isUp = dto.isUp,
                                    lastUpdated = updatedFormatted,
                                    isLive = !dto.isStale && !dto.isIndicative,
                                )
                            )
                        }
                    }
                    if (newGlobals.isNotEmpty()) {
                        _globalCommodities.value = newGlobals
                    }
                } else if (data.gold24kInr != null) {
                    val p24 = data.gold24kInr.price
                    val p22 = data.gold22kInr?.price ?: (p24 * 22 / 24)
                    val p18 = data.gold18kInr?.price ?: (p24 * 18 / 24)
                    val pSilv = data.silver1kgInr?.price ?: 135000.0

                    _homeRates.value = listOf(
                        GoldRateItem("Gold 24K", "999 Purity", "10g", p24, data.gold24kInr.changeValue, data.gold24kInr.changePercent, isUp = data.gold24kInr.changeValue >= 0, lastUpdated = updatedFormatted, isLive = true),
                        GoldRateItem("Gold 22K", "916 Hallmark", "10g", p22, 0.0, 0.0, isUp = true, lastUpdated = updatedFormatted, isLive = true),
                        GoldRateItem("Gold 18K", "750 Jewellery", "10g", p18, 0.0, 0.0, isUp = true, lastUpdated = updatedFormatted, isLive = true),
                        GoldRateItem("Silver 999", "Fine Silver", "1kg", pSilv, 0.0, 0.0, isUp = true, lastUpdated = updatedFormatted, isLive = true),
                    )
                }

                // Update Section A, B, D, and E flows
                data.bjSellingRates?.let { _sellingRateConfigs.value = it }
                data.associationRates?.let { _associationRates.value = it }
                data.coimbatoreAssociationRates?.let { _coimbatoreRates.value = it }
                data.localBullionRates?.let { _localBullionRates.value = it }
                data.mcxFutures?.let { _mcxFutures.value = it }

                true
            } else {
                _isBackendConnected.value = false
                false
            }
        } catch (e: Exception) {
            Log.w(TAG, "Backend unreachable: ${e.message}")
            _isBackendConnected.value = false
            false
        }
    }

    suspend fun refreshLocalRates(): Boolean {
        return try {
            val response = NetworkClient.apiService.getLocalRates()
            if (response.isSuccessful && response.body() != null) {
                val rates = response.body()!!
                if (rates.isNotEmpty()) {
                    val tnList = rates.map { dto ->
                        val cityName = dto.city ?: dto.hubCity ?: "Tamil Nadu"
                        val reg = dto.region ?: "Dealer Quote"
                        CityGoldRate(
                            cityName = cityName,
                            regionTag = reg,
                            gold24kPrice = if (dto.gold24k10g > 0) dto.gold24k10g else dto.sellRate,
                            gold22kPrice = if (dto.gold22k10g > 0) dto.gold22k10g else (dto.sellRate * 22 / 24),
                            changeAmount = dto.premiumDiscount,
                            isUp = dto.premiumDiscount >= 0,
                            isLive = true,
                        )
                    }
                    _tamilNaduRates.value = tnList
                }
                true
            } else {
                false
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error fetching local rates: ${e.message}")
            false
        }
    }

    suspend fun refreshAiOutlook(instrument: String = "GOLD_24K_INR"): Boolean {
        return try {
            val response = NetworkClient.apiService.getAiMarketOutlook(instrument)
            if (response.isSuccessful && response.body() != null) {
                _aiOutlook.value = response.body()
                true
            } else false
        } catch (e: Exception) {
            Log.w(TAG, "Error fetching AI Outlook: ${e.message}")
            false
        }
    }

    suspend fun refreshBusinessProfile(): Boolean {
        return try {
            val response = NetworkClient.apiService.getBusinessProfile()
            if (response.isSuccessful && response.body() != null) {
                _businessProfile.value = response.body()
                true
            } else false
        } catch (e: Exception) {
            Log.w(TAG, "Error fetching Business Profile: ${e.message}")
            false
        }
    }

    suspend fun refreshRateHistory(instrument: String? = null, category: String? = null): Boolean {
        return try {
            val response = NetworkClient.apiService.getRatesHistory(instrument, category)
            if (response.isSuccessful && response.body() != null) {
                _rateHistory.value = response.body()!!
                true
            } else false
        } catch (e: Exception) {
            Log.w(TAG, "Error fetching Rate History: ${e.message}")
            false
        }
    }

    suspend fun getCandles(symbol: String = "GOLD_24K_INR", interval: String = "1h", limit: Int = 30): List<CandleDto> {
        return try {
            val response = NetworkClient.apiService.getCandles(symbol, interval, limit)
            if (response.isSuccessful && response.body() != null) {
                response.body()!!.candles
            } else {
                emptyList()
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error fetching candles: ${e.message}")
            emptyList()
        }
    }

    suspend fun refreshAlerts(): Boolean {
        return try {
            val response = NetworkClient.apiService.getAlerts()
            if (response.isSuccessful && response.body() != null) {
                val dtoList = response.body()!!
                val mapped = dtoList.map { dto ->
                    PriceAlert(
                        id = dto.id.toString(),
                        metalName = "${dto.symbol} Target",
                        targetPrice = dto.targetPrice,
                        isAboveTrigger = dto.condition == "ABOVE",
                        isEnabled = dto.isActive,
                        createdAt = dto.createdAt.take(10),
                    )
                }
                if (mapped.isNotEmpty()) {
                    _alerts.value = mapped
                }
                true
            } else {
                false
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error fetching alerts: ${e.message}")
            false
        }
    }

    suspend fun createAlert(symbol: String, targetPrice: Double, isAbove: Boolean): Boolean {
        return try {
            val request = CreateAlertRequest(
                symbol = symbol,
                targetPrice = targetPrice,
                condition = if (isAbove) "ABOVE" else "BELOW",
            )
            val response = NetworkClient.apiService.createAlert(request)
            if (response.isSuccessful) {
                refreshAlerts()
                true
            } else {
                false
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error creating alert: ${e.message}")
            false
        }
    }

    suspend fun toggleAlert(alertId: String, isEnabled: Boolean): Boolean {
        return try {
            val id = alertId.toLongOrNull() ?: return false
            val response = NetworkClient.apiService.toggleAlert(id, isEnabled)
            if (response.isSuccessful) {
                refreshAlerts()
                true
            } else {
                false
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error toggling alert: ${e.message}")
            false
        }
    }

    suspend fun refreshPurchases(): Boolean {
        return try {
            val response = NetworkClient.apiService.getPurchases()
            if (response.isSuccessful && response.body() != null) {
                val dtoList = response.body()!!
                val mapped = dtoList.map { dto ->
                    PurchaseRecord(
                        invoiceNo = dto.invoiceNo,
                        date = dto.purchaseDate,
                        itemName = "${dto.purity} ${dto.itemName}",
                        weightGram = dto.weightGrams,
                        amountPaid = dto.totalAmount,
                        status = dto.status,
                    )
                }
                if (mapped.isNotEmpty()) {
                    _purchases.value = mapped
                }
                true
            } else {
                false
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error fetching purchases: ${e.message}")
            false
        }
    }

    suspend fun createPurchase(record: PurchaseRecord): Boolean {
        return try {
            val request = CreatePurchaseRequest(
                invoiceNo = record.invoiceNo,
                itemName = record.itemName,
                metalType = if (record.itemName.contains("Silver", ignoreCase = true)) "SILVER" else "GOLD",
                purity = if (record.itemName.contains("24K")) "24K" else if (record.itemName.contains("22K")) "22K" else "999",
                weightGrams = record.weightGram,
                ratePerGram = record.amountPaid / if (record.weightGram > 0) record.weightGram else 1.0,
                totalAmount = record.amountPaid,
                purchaseDate = record.date,
                status = record.status,
            )
            val response = NetworkClient.apiService.createPurchase(request)
            if (response.isSuccessful) {
                refreshPurchases()
                true
            } else {
                false
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error creating purchase: ${e.message}")
            false
        }
    }

    // Synchronous compatibility getters
    fun getHomeGoldRates(): List<GoldRateItem> = _homeRates.value
    fun getGlobalCommodities(): List<GlobalCommodity> = _globalCommodities.value
    fun getIndiaCityRates(): List<CityGoldRate> = _indiaCityRates.value
    fun getTamilNaduDistrictRates(): List<CityGoldRate> = _tamilNaduRates.value
    fun getSampleAlerts(): List<PriceAlert> = _alerts.value
    fun getPurchaseHistory(): List<PurchaseRecord> = _purchases.value
}
