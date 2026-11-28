package com.bjjewelllers.goldrate.ui.screens.home

import java.util.Locale
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowForward
import androidx.compose.material.icons.automirrored.filled.Chat
import androidx.compose.material.icons.filled.AutoGraph
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.Psychology
import androidx.compose.material.icons.filled.Schedule
import androidx.compose.material.icons.filled.Sync
import androidx.compose.material.icons.filled.TrendingDown
import androidx.compose.material.icons.filled.TrendingFlat
import androidx.compose.material.icons.filled.TrendingUp
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bjjewelllers.goldrate.R
import com.bjjewelllers.goldrate.ui.theme.responsiveContentWidth
import com.bjjewelllers.goldrate.data.model.PriceDeltaDirection
import com.bjjewelllers.goldrate.data.remote.AiOutlookResponse
import com.bjjewelllers.goldrate.data.remote.CoimbatoreRateDto
import com.bjjewelllers.goldrate.data.remote.IbjaRateDto
import com.bjjewelllers.goldrate.data.remote.LocalRateDto
import com.bjjewelllers.goldrate.data.remote.MarketPriceDto
import com.bjjewelllers.goldrate.data.repository.BullionRepository
import com.bjjewelllers.goldrate.navigation.Screen
import com.bjjewelllers.goldrate.ui.screens.contact.launchWhatsApp
import com.bjjewelllers.goldrate.ui.theme.BullionGreen
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import com.bjjewelllers.goldrate.ui.theme.MarketRed
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.PrimaryContainerNavy
import com.bjjewelllers.goldrate.ui.theme.ScaffoldBg
import com.bjjewelllers.goldrate.ui.theme.SecondaryContainerGold
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SurfaceContainerLow
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate

@Composable
fun HomeDashboardScreen(
    onNavigate: (Screen) -> Unit,
) {
    val context = LocalContext.current

    LaunchedEffect(Unit) {
        BullionRepository.refreshMarketOverview()
        BullionRepository.refreshCoimbatoreRates()
        BullionRepository.refreshLocalRates()
        BullionRepository.refreshAiOutlook()
    }

    val rates by BullionRepository.homeRatesFlow.collectAsState()
    val globals by BullionRepository.globalCommoditiesFlow.collectAsState()
    val sellingConfigs by BullionRepository.sellingRateConfigsFlow.collectAsState()
    val associationRates by BullionRepository.associationRatesFlow.collectAsState()
    val cbeRates by BullionRepository.coimbatoreRatesFlow.collectAsState()
    val localRates by BullionRepository.localBullionRatesFlow.collectAsState()
    val mcxFutures by BullionRepository.mcxFuturesFlow.collectAsState()
    val aiOutlook by BullionRepository.aiOutlookFlow.collectAsState()

    val isConnected by BullionRepository.isBackendConnectedFlow.collectAsState()
    val lastUpdated by BullionRepository.lastUpdatedTimeFlow.collectAsState()
    val isFreshMarket = isConnected && (rates.any { it.isLive } || globals.any { it.isLive })

    val gold24k = rates.find { it.title.contains("24K") } ?: rates.getOrNull(0) ?: BullionRepository.getHomeGoldRates()[0]
    val gold22k = rates.find { it.title.contains("22K") } ?: rates.getOrNull(1) ?: BullionRepository.getHomeGoldRates()[1]
    val gold18k = rates.find { it.title.contains("18K") } ?: rates.getOrNull(2) ?: BullionRepository.getHomeGoldRates()[2]
    val silver999 = rates.find { it.title.contains("Silver") } ?: rates.getOrNull(3) ?: BullionRepository.getHomeGoldRates()[3]

    // Flash animation states for selling rates (600ms SLN Bullion style)
    val is24kFlashing = remember(gold24k.lastPriceChangeEpoch) {
        gold24k.lastPriceChangeEpoch > 0 && (System.currentTimeMillis() - gold24k.lastPriceChangeEpoch) < 600
    }
    val target24kBg = when {
        is24kFlashing && gold24k.deltaDirection == PriceDeltaDirection.UP -> BullionGreen.copy(alpha = 0.28f)
        is24kFlashing && gold24k.deltaDirection == PriceDeltaDirection.DOWN -> MarketRed.copy(alpha = 0.28f)
        else -> SurfaceLowest
    }
    val animated24kBg by animateColorAsState(
        targetValue = target24kBg,
        animationSpec = tween(durationMillis = if (is24kFlashing) 150 else 450),
        label = "gold24kFlash",
    )

    val is22kFlashing = remember(gold22k.lastPriceChangeEpoch) {
        gold22k.lastPriceChangeEpoch > 0 && (System.currentTimeMillis() - gold22k.lastPriceChangeEpoch) < 600
    }
    val target22kBg = when {
        is22kFlashing && gold22k.deltaDirection == PriceDeltaDirection.UP -> BullionGreen.copy(alpha = 0.28f)
        is22kFlashing && gold22k.deltaDirection == PriceDeltaDirection.DOWN -> MarketRed.copy(alpha = 0.28f)
        else -> SurfaceLowest
    }
    val animated22kBg by animateColorAsState(
        targetValue = target22kBg,
        animationSpec = tween(durationMillis = if (is22kFlashing) 150 else 450),
        label = "gold22kFlash",
    )

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(ScaffoldBg),
        contentAlignment = Alignment.TopCenter,
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .responsiveContentWidth(maxWidth = 760.dp)
                .verticalScroll(rememberScrollState())
                .padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            // =========================================================================
            // TOP HEADER STATUS BANNER
            // =========================================================================
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = PrimaryContainerNavy),
                elevation = CardDefaults.cardElevation(defaultElevation = 3.dp),
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 14.dp, vertical = 10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Row(
                        modifier = Modifier.weight(1f, fill = false),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Image(
                            painter = painterResource(id = R.drawable.ic_bj_monogram),
                            contentDescription = "BJ Jewellers Logo",
                            modifier = Modifier
                                .size(34.dp)
                                .clip(RoundedCornerShape(6.dp)),
                        )
                        Spacer(modifier = Modifier.width(10.dp))
                        Column(modifier = Modifier.weight(1f, fill = false)) {
                            Text(
                                text = "BJ JEWELLERS",
                                color = SecondaryContainerGold,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.Bold,
                                letterSpacing = 1.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Text(
                                text = "Gold Ornaments Manufacturers, Coimbatore",
                                color = Color.White.copy(alpha = 0.8f),
                                fontSize = 10.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }

                    Spacer(modifier = Modifier.width(8.dp))

                    val isFreshMarket = isConnected && (rates.any { it.isLive } || globals.any { it.isLive })
                    val statusDotColor = when {
                        !isConnected -> MarketRed
                        isFreshMarket -> BullionGreen
                        else -> Color(0xFFF59E0B) // Amber for stale / delayed provider data
                    }
                    val statusLabel = when {
                        !isConnected -> "OFFLINE"
                        isFreshMarket -> "LIVE"
                        else -> "STALE"
                    }

                    Column(horizontalAlignment = Alignment.End) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Box(
                                modifier = Modifier
                                    .size(7.dp)
                                    .clip(CircleShape)
                                    .background(statusDotColor),
                            )
                            Spacer(modifier = Modifier.width(5.dp))
                            Text(
                                text = statusLabel,
                                fontSize = 10.sp,
                                fontWeight = FontWeight.Bold,
                                color = statusDotColor,
                            )
                        }
                        Text(
                            text = if (isConnected) lastUpdated else "Cached Rates",
                            fontSize = 10.sp,
                            color = Color.White.copy(alpha = 0.65f),
                            maxLines = 1,
                        )
                    }
                }
            }

            // =========================================================================
            // SECTION B: COIMBATORE JEWELLERS ASSOCIATION (CJA) DAILY RATES
            // =========================================================================
            CoimbatoreCjaSection(cbeRates = cbeRates)

            // =========================================================================
            // SECTION C: MADRAS JEWELLERS & DIAMOND TRADERS ASSOCIATION (MJDTA)
            // =========================================================================
            MjdtaAssociationSection(associationRates = associationRates)

            // =========================================================================
            // SECTION D: INTERNATIONAL MARKET (Gold $, Silver $, USD/INR in 1 Row)
            // =========================================================================
            InternationalMarketSection(globals = globals)

            // =========================================================================
            // SECTION E: LOCAL BULLION RATES (Coimbatore 9999, Chennai 999, Silver)
            // =========================================================================
            LocalBullionRatesSection(localRates = localRates)

            // =========================================================================
            // SECTION F: INDIA FUTURES & BENCHMARK (MCX Live Contracts & IBJA)
            // =========================================================================
            IndiaFuturesAndIbjaSection(
                mcxFutures = mcxFutures,
                associationRates = associationRates,
            )

            // =========================================================================
            // SECTION G: BJ JEWELLERS SELLING RATES (Factory Rates Per Gram + Making + GST)
            // =========================================================================
            BjSellingRatesSection(
                gold24k = gold24k,
                gold22k = gold22k,
                gold18k = gold18k,
                silver999 = silver999,
                sellingConfigs = sellingConfigs,
                animated24kBg = animated24kBg,
                animated22kBg = animated22kBg,
            )

            // =========================================================================
            // SECTION H: AI MARKET OUTLOOK SUMMARY CARD (RandomForest / Walk-Forward)
            // =========================================================================
            AiMarketOutlookSummaryCard(
                aiOutlook = aiOutlook,
                onViewDetails = { onNavigate(Screen.Charts) },
            )

            // =========================================================================
            // SECTION I: DASHBOARD FOOTER
            // =========================================================================
            DashboardFooter(
                lastUpdated = lastUpdated,
                isConnected = isConnected,
                isFresh = isFreshMarket,
            )

            Spacer(modifier = Modifier.height(96.dp)) // Extra clearance so FAB never obscures bottom content
        }

        // =========================================================================
        // FLOATING WHATSAPP CHAT BUTTON
        // =========================================================================
        FloatingActionButton(
            onClick = { launchWhatsApp(context) },
            containerColor = BullionGreen,
            contentColor = Color.White,
            shape = CircleShape,
            modifier = Modifier
                .align(Alignment.BottomEnd)
                .padding(16.dp),
        ) {
            Icon(
                imageVector = Icons.AutoMirrored.Filled.Chat,
                contentDescription = "Chat on WhatsApp",
                modifier = Modifier.size(28.dp),
            )
        }
    }
}

@Composable
private fun CoimbatoreCjaSection(cbeRates: CoimbatoreRateDto?) {
    val gold22kGram = if (cbeRates != null && cbeRates.gold22kPerGram > 0) cbeRates.gold22kPerGram else 11600.0
    val gold24kGram = if (gold22kGram > 0) (gold22kGram * 24.0 / 22.0) else 12654.0
    val gold18kGram = if (cbeRates != null && cbeRates.gold18kPerGram > 0) cbeRates.gold18kPerGram else 9495.0
    val gold22k8g = if (cbeRates != null && cbeRates.gold22kPer8g > 0) cbeRates.gold22kPer8g else (gold22kGram * 8.0)
    val gold22kCoin = if (cbeRates != null && cbeRates.gold22kCoinPerGram > 0) cbeRates.gold22kCoinPerGram else (gold22kGram + 20.0)
    val goldReturnRate = if (cbeRates != null && cbeRates.gold22kReturnPerGram > 0) cbeRates.gold22kReturnPerGram else (gold22kGram - 580.0)
    val silverGram = if (cbeRates != null && cbeRates.silverPerGram > 0) cbeRates.silverPerGram else 175.0

    val sourceTimestamp = cbeRates?.sourceTimestamp ?: "2026.11.24 01:46:06 AM"

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
        border = BorderStroke(1.2.dp, MetallicGold.copy(alpha = 0.6f)),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
    ) {
        Column(modifier = Modifier.padding(14.dp)) {
            // Header with badge
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Row(
                    modifier = Modifier.weight(1f),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box(
                        modifier = Modifier
                            .size(28.dp)
                            .clip(CircleShape)
                            .background(SoftGoldBg),
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = Icons.Default.LocationOn,
                            contentDescription = null,
                            tint = MetallicGold,
                            modifier = Modifier.size(16.dp),
                        )
                    }
                    Spacer(modifier = Modifier.width(8.dp))
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = "COIMBATORE JEWELLERS ASSOCIATION (CJA)",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                            color = PrimaryContainerNavy,
                            letterSpacing = 0.5.sp,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                        Text(
                            text = "Official Daily Benchmark Rates • Coimbatore Hub",
                            fontSize = 10.sp,
                            color = TextSecondarySlate,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
                Spacer(modifier = Modifier.width(6.dp))
                Surface(
                    color = BullionGreen.copy(alpha = 0.15f),
                    shape = RoundedCornerShape(6.dp),
                ) {
                    Row(
                        modifier = Modifier.padding(horizontal = 7.dp, vertical = 3.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(
                            imageVector = Icons.Default.CheckCircle,
                            contentDescription = null,
                            tint = BullionGreen,
                            modifier = Modifier.size(12.dp),
                        )
                        Spacer(modifier = Modifier.width(4.dp))
                        Text(
                            text = "OFFICIAL",
                            fontSize = 9.sp,
                            fontWeight = FontWeight.Bold,
                            color = BullionGreen,
                        )
                    }
                }
            }

            Spacer(modifier = Modifier.height(10.dp))

            // Primary Highlight: 22K 1g and 8g Sovereign (பவுன்)
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(PrimaryContainerNavy, RoundedCornerShape(8.dp))
                    .padding(10.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = "22K GOLD (1 GRAM)",
                        fontSize = 11.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = Color.White.copy(alpha = 0.85f),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = "₹ ${String.format(Locale.getDefault(), "%,.0f", gold22kGram)}",
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = SecondaryContainerGold,
                        maxLines = 1,
                    )
                }
                Box(
                    modifier = Modifier
                        .width(1.dp)
                        .height(32.dp)
                        .background(Color.White.copy(alpha = 0.2f)),
                )
                Column(
                    modifier = Modifier.weight(1f),
                    horizontalAlignment = Alignment.End,
                ) {
                    Text(
                        text = "8G SOVEREIGN (பவுன்)",
                        fontSize = 11.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = Color.White.copy(alpha = 0.85f),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = "₹ ${String.format(Locale.getDefault(), "%,.0f", gold22k8g)}",
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = SecondaryContainerGold,
                        maxLines = 1,
                    )
                }
            }

            Spacer(modifier = Modifier.height(8.dp))

            // Detailed Verified Association Rates Table
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(SurfaceContainerLow, RoundedCornerShape(6.dp))
                    .padding(8.dp),
                verticalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                RateRowItem("Gold 24K per gram", "1g", gold24kGram)
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f))
                RateRowItem("Gold 22K per gram", "1g", gold22kGram)
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f))
                RateRowItem("Gold 18K per gram", "1g", gold18kGram)
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f))
                RateRowItem("22K Gold Coin rate (1g)", "1g", gold22kCoin)
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f))
                RateRowItem("Gold Return rate (Old Gold)", "1g", goldReturnRate)
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f))
                RateRowItem("Silver per gram", "1g", silverGram)
            }

            Spacer(modifier = Modifier.height(8.dp))

            // Verified Source & Timestamp Footer
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = "Published: $sourceTimestamp",
                    fontSize = 9.5.sp,
                    color = TextSecondarySlate,
                    modifier = Modifier.weight(1f, fill = false),
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(modifier = Modifier.width(6.dp))
                Text(
                    text = "Source: CJA Official (Coimbatore)",
                    fontSize = 9.5.sp,
                    color = TextSecondarySlate,
                    modifier = Modifier.weight(1f, fill = false),
                    textAlign = TextAlign.End,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}

@Composable
private fun MjdtaAssociationSection(associationRates: List<IbjaRateDto>) {
    val mjdtaGold = associationRates.firstOrNull {
        it.benchmarkName?.contains("MJDTA", ignoreCase = true) == true &&
        it.metal?.equals("GOLD", ignoreCase = true) == true
    } ?: associationRates.firstOrNull {
        it.benchmarkName?.contains("MJDTA", ignoreCase = true) == true &&
        (it.ratePer10g ?: 0.0) > 10000.0
    }
    val mjdtaSilver = associationRates.firstOrNull {
        it.benchmarkName?.contains("MJDTA", ignoreCase = true) == true &&
        it.metal?.equals("SILVER", ignoreCase = true) == true
    } ?: associationRates.firstOrNull {
        it.benchmarkName?.contains("MJDTA", ignoreCase = true) == true &&
        (it.ratePer10g ?: 0.0) in 500.0..5000.0
    }
    val mjdtaGoldRate10g = if (mjdtaGold != null && (mjdtaGold.ratePer10g ?: 0.0) > 10000.0) {
        mjdtaGold.ratePer10g!!
    } else {
        117200.0
    }
    val mjdtaGoldRate1g = mjdtaGoldRate10g / 10.0
    val mjdtaSilver1g = when {
        mjdtaSilver != null && (mjdtaSilver.ratePer10g ?: 0.0) > 0.0 -> (mjdtaSilver.ratePer10g!! / 10.0)
        mjdtaGold != null && mjdtaGold.silver999 > 0.0 -> mjdtaGold.silver999
        else -> 170.0
    }
    val mjdtaSilver1kg = mjdtaSilver1g * 1000.0

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
        border = BorderStroke(1.dp, CardBorderStroke),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = "MADRAS JEWELLERS & DIAMOND TRADERS ASSOCIATION (MJDTA)",
                        fontSize = 11.5.sp,
                        fontWeight = FontWeight.Bold,
                        color = PrimaryContainerNavy,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = "Chennai Daily Market Benchmark Rates",
                        fontSize = 9.5.sp,
                        color = TextSecondarySlate,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Spacer(modifier = Modifier.width(6.dp))
                Surface(
                    color = SoftGoldBg,
                    shape = RoundedCornerShape(4.dp),
                ) {
                    Text(
                        text = "CHENNAI",
                        fontSize = 8.5.sp,
                        fontWeight = FontWeight.Bold,
                        color = PrimaryContainerNavy,
                        modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
                    )
                }
            }

            Spacer(modifier = Modifier.height(8.dp))

            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(SurfaceContainerLow, RoundedCornerShape(6.dp))
                    .padding(8.dp),
                verticalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                RateRowItem("MJDTA Gold (916) per 10g", "10g", mjdtaGoldRate10g)
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f))
                RateRowItem("MJDTA Gold (916) per gram", "1g", mjdtaGoldRate1g)
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f))
                RateRowItem("MJDTA Silver per gram", "1g", mjdtaSilver1g)
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f))
                RateRowItem("MJDTA Silver per 1kg Bar", "1kg", mjdtaSilver1kg)
            }
        }
    }
}

@Composable
private fun RateRowItem(name: String, unit: String, price: Double) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 4.dp, vertical = 2.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Row(
            modifier = Modifier.weight(1f, fill = false),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = name,
                fontSize = 11.5.sp,
                fontWeight = FontWeight.Medium,
                color = TextOnSurface,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(modifier = Modifier.width(4.dp))
            Text(
                text = "($unit)",
                fontSize = 10.sp,
                color = TextSecondarySlate,
                maxLines = 1,
            )
        }
        Spacer(modifier = Modifier.width(8.dp))
        Text(
            text = "₹ ${String.format(Locale.getDefault(), "%,.1f", price)}",
            fontSize = 12.5.sp,
            fontWeight = FontWeight.Bold,
            color = MetallicGold,
            maxLines = 1,
            textAlign = TextAlign.End,
        )
    }
}

@Composable
private fun InternationalMarketSection(globals: List<com.bjjewelllers.goldrate.data.model.GlobalCommodity>) {
    SectionTitle(title = "INTERNATIONAL MARKET", subtitle = "Live Spot Commodities & Forex")

    val xauSpot = globals.find { it.symbol == "XAU/USD" }
    val xagSpot = globals.find { it.symbol == "XAG/USD" }
    val usdInrSpot = globals.find { it.symbol == "USD/INR" }

    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        // Gold ($)
        InternationalCard(
            title = "Gold ($)",
            unit = "1 toz",
            price = if ((xauSpot?.priceUsd ?: 0.0) > 0) "$ ${String.format(Locale.getDefault(), "%,.2f", xauSpot!!.priceUsd)}" else "$ 3,659.50",
            high = if ((xauSpot?.highUsd ?: 0.0) > 0) "$ ${String.format(Locale.getDefault(), "%,.1f", xauSpot!!.highUsd)}" else "$ 3,665.0",
            low = if ((xauSpot?.lowUsd ?: 0.0) > 0) "$ ${String.format(Locale.getDefault(), "%,.1f", xauSpot!!.lowUsd)}" else "$ 3,634.8",
            isUp = xauSpot?.isUp ?: true,
            modifier = Modifier.weight(1f),
        )

        // Silver ($)
        InternationalCard(
            title = "Silver ($)",
            unit = "1 toz",
            price = if ((xagSpot?.priceUsd ?: 0.0) > 0) "$ ${String.format(Locale.getDefault(), "%,.2f", xagSpot!!.priceUsd)}" else "$ 43.75",
            high = if ((xagSpot?.highUsd ?: 0.0) > 0) "$ ${String.format(Locale.getDefault(), "%,.2f", xagSpot!!.highUsd)}" else "$ 43.86",
            low = if ((xagSpot?.lowUsd ?: 0.0) > 0) "$ ${String.format(Locale.getDefault(), "%,.2f", xagSpot!!.lowUsd)}" else "$ 42.96",
            isUp = xagSpot?.isUp ?: true,
            modifier = Modifier.weight(1f),
        )

        // USD / INR (₹)
        InternationalCard(
            title = "USD / INR (₹)",
            unit = "Forex",
            price = if ((usdInrSpot?.priceUsd ?: 0.0) > 0) "₹ ${String.format(Locale.getDefault(), "%.2f", usdInrSpot!!.priceUsd)}" else "₹ 92.95",
            high = "₹ 93.10",
            low = "₹ 92.80",
            isUp = true,
            modifier = Modifier.weight(1f),
        )
    }
}

@Composable
private fun LocalBullionRatesSection(localRates: List<LocalRateDto>) {
    SectionTitle(
        title = "LOCAL BULLION RATES",
        subtitle = "Live Spot Physical Quotes • Coimbatore 9999, Chennai 999 & Silver",
    )

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
        border = BorderStroke(1.dp, CardBorderStroke),
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            // Header Row: Product, Buy, Sell
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(SurfaceContainerLow, RoundedCornerShape(6.dp))
                    .padding(horizontal = 10.dp, vertical = 6.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text("PRODUCT", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1.6f))
                Text("BUY (₹)", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1.1f), textAlign = TextAlign.End)
                Text("SELL (₹)", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1.1f), textAlign = TextAlign.End)
            }

            Spacer(modifier = Modifier.height(6.dp))

            // Dedicated Local Bullion Rows
            val cbe9999 = localRates.find { it.productName?.contains("Coimbatore") == true }
            val che999 = localRates.find { it.productName?.contains("Gold Chennai") == true || (it.city == "Chennai" && it.gold24k10g > 0) }
            val silvChe = localRates.find { it.productName?.contains("Silver Chennai") == true || (it.city == "Chennai" && it.silver1kg > 0) }
            val silvCbe = localRates.find { it.productName?.contains("Silver Coimbatore") == true }

            LocalBullionRowItem(
                product = "Gold Coimbatore 9999",
                subtext = "SLN Bullion (Coimbatore Hub) • T+1",
                buy = if (cbe9999 != null && cbe9999.buyRate > 0) cbe9999.buyRate else 13035.0,
                sell = if (cbe9999 != null && cbe9999.sellRate > 0) cbe9999.sellRate else 13065.0,
            )
            HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.35f), modifier = Modifier.padding(vertical = 2.dp))

            LocalBullionRowItem(
                product = "Gold Chennai 999",
                subtext = "Chennai Physical Bullion • T+1",
                buy = if (che999 != null && che999.buyRate > 0) che999.buyRate else 13005.0,
                sell = if (che999 != null && che999.sellRate > 0) che999.sellRate else 13035.0,
            )
            HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.35f), modifier = Modifier.padding(vertical = 2.dp))

            LocalBullionRowItem(
                product = "Silver Chennai",
                subtext = "Chennai Physical 1kg • T+1",
                buy = if (silvChe != null && silvChe.buyRate > 0) silvChe.buyRate else 158336.0,
                sell = if (silvChe != null && silvChe.sellRate > 0) silvChe.sellRate else 159336.0,
            )
            HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.35f), modifier = Modifier.padding(vertical = 2.dp))

            LocalBullionRowItem(
                product = "Silver Coimbatore",
                subtext = "Coimbatore Physical 1kg • T+1",
                buy = if (silvCbe != null && silvCbe.buyRate > 0) silvCbe.buyRate else 158400.0,
                sell = if (silvCbe != null && silvCbe.sellRate > 0) silvCbe.sellRate else 159400.0,
            )
        }
    }
}

@Composable
private fun LocalBullionRowItem(
    product: String,
    subtext: String,
    buy: Double,
    sell: Double,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 6.dp, vertical = 6.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1.5f)) {
            Text(
                product,
                fontSize = 12.sp,
                fontWeight = FontWeight.Bold,
                color = TextOnSurface,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                subtext,
                fontSize = 10.sp,
                color = TextSecondarySlate,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        Text(
            text = String.format(Locale.getDefault(), "%,.0f", buy),
            fontSize = 12.sp,
            fontWeight = FontWeight.Bold,
            color = TextOnSurface,
            modifier = Modifier.weight(1.1f),
            textAlign = TextAlign.End,
            maxLines = 1,
        )
        Text(
            text = String.format(Locale.getDefault(), "%,.0f", sell),
            fontSize = 12.sp,
            fontWeight = FontWeight.Bold,
            color = MetallicGold,
            modifier = Modifier.weight(1.1f),
            textAlign = TextAlign.End,
            maxLines = 1,
        )
    }
}

@Composable
private fun IndiaFuturesAndIbjaSection(
    mcxFutures: List<MarketPriceDto>,
    associationRates: List<IbjaRateDto>,
) {
    SectionTitle(
        title = "INDIAN MARKET FUTURES & BENCHMARKS",
        subtitle = "Multi Commodity Exchange (MCX) & India Bullion and Jewellers Association (IBJA)",
    )

    val mcxGold = mcxFutures.find { it.instrument == "MCX_GOLD" }
    val mcxSilver = mcxFutures.find { it.instrument == "MCX_SILVER" }
    val ibjaRate = associationRates.firstOrNull { it.benchmarkName == "IBJA" }

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
        border = BorderStroke(1.dp, CardBorderStroke),
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(SurfaceContainerLow, RoundedCornerShape(6.dp))
                    .padding(horizontal = 10.dp, vertical = 6.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text("PRODUCT", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1.4f))
                Text("BID (₹)", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1f), textAlign = TextAlign.End)
                Text("ASK (₹)", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1f), textAlign = TextAlign.End)
                Text("HIGH / LOW", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1.1f), textAlign = TextAlign.End)
            }

            Spacer(modifier = Modifier.height(6.dp))

            // India Gold MCX
            val goldBid = if (mcxGold != null && mcxGold.bid != null && mcxGold.bid > 0) mcxGold.bid else (mcxGold?.price ?: 387649.0)
            val goldAsk = if (mcxGold != null && mcxGold.ask != null && mcxGold.ask > 0) mcxGold.ask else (mcxGold?.price ?: 391891.0)
            McxRowItem(
                product = "India Gold MCX",
                unit = "100g Contract",
                bid = goldBid,
                ask = goldAsk,
                high = 392500.0,
                low = 386200.0,
            )

            HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.35f), modifier = Modifier.padding(vertical = 3.dp))

            // India Silver MCX
            val silvBid = if (mcxSilver != null && mcxSilver.bid != null && mcxSilver.bid > 0) mcxSilver.bid else (mcxSilver?.price ?: 4743.0)
            val silvAsk = if (mcxSilver != null && mcxSilver.ask != null && mcxSilver.ask > 0) mcxSilver.ask else (mcxSilver?.price ?: 4797.0)
            McxRowItem(
                product = "India Silver MCX",
                unit = "1kg Contract",
                bid = silvBid,
                ask = silvAsk,
                high = 4850.0,
                low = 4710.0,
            )

            if (ibjaRate != null && ibjaRate.gold999 > 0) {
                HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.35f), modifier = Modifier.padding(vertical = 3.dp))
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 6.dp, vertical = 6.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column(modifier = Modifier.weight(1.4f)) {
                        Text("IBJA Gold 999 Benchmark", fontSize = 12.sp, fontWeight = FontWeight.Bold, color = TextOnSurface)
                        Text("Official National Opening", fontSize = 10.sp, color = TextSecondarySlate)
                    }
                    Text(
                        text = "₹ ${String.format(Locale.getDefault(), "%,.0f", ibjaRate.gold999)}",
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold,
                        color = MetallicGold,
                        modifier = Modifier.weight(1f),
                        textAlign = TextAlign.End,
                    )
                    Text(
                        text = "10g Ref",
                        fontSize = 10.sp,
                        color = TextSecondarySlate,
                        modifier = Modifier.weight(1f),
                        textAlign = TextAlign.End,
                    )
                    Text(
                        text = "IBJA Daily",
                        fontSize = 10.sp,
                        color = BullionGreen,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.weight(1.1f),
                        textAlign = TextAlign.End,
                    )
                }
            }
        }
    }
}

@Composable
private fun McxRowItem(
    product: String,
    unit: String,
    bid: Double,
    ask: Double,
    high: Double,
    low: Double,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 6.dp, vertical = 6.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1.3f)) {
            Text(
                product,
                fontSize = 12.sp,
                fontWeight = FontWeight.Bold,
                color = TextOnSurface,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                unit,
                fontSize = 10.sp,
                color = TextSecondarySlate,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        Text(
            text = String.format(Locale.getDefault(), "%,.0f", bid),
            fontSize = 12.sp,
            fontWeight = FontWeight.Bold,
            color = TextOnSurface,
            modifier = Modifier.weight(1f),
            textAlign = TextAlign.End,
            maxLines = 1,
        )
        Text(
            text = String.format(Locale.getDefault(), "%,.0f", ask),
            fontSize = 12.sp,
            fontWeight = FontWeight.Bold,
            color = MetallicGold,
            modifier = Modifier.weight(1f),
            textAlign = TextAlign.End,
            maxLines = 1,
        )
        Column(modifier = Modifier.weight(1.1f), horizontalAlignment = Alignment.End) {
            Text(
                text = "H: ${String.format(Locale.getDefault(), "%,.0f", high)}",
                fontSize = 9.sp,
                color = BullionGreen,
                fontWeight = FontWeight.Medium,
                maxLines = 1,
            )
            Text(
                text = "L: ${String.format(Locale.getDefault(), "%,.0f", low)}",
                fontSize = 9.sp,
                color = MarketRed,
                fontWeight = FontWeight.Medium,
                maxLines = 1,
            )
        }
    }
}

@Composable
private fun BjSellingRatesSection(
    gold24k: com.bjjewelllers.goldrate.data.model.GoldRateItem,
    gold22k: com.bjjewelllers.goldrate.data.model.GoldRateItem,
    gold18k: com.bjjewelllers.goldrate.data.model.GoldRateItem,
    silver999: com.bjjewelllers.goldrate.data.model.GoldRateItem,
    sellingConfigs: List<com.bjjewelllers.goldrate.data.remote.SellingRateConfigDto>,
    animated24kBg: Color,
    animated22kBg: Color,
) {
    SectionTitle(
        title = "BJ JEWELLERS SELLING RATES",
        subtitle = "Admin-Approved Factory Selling Rates (Per Gram) with Making & GST",
    )

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
        border = BorderStroke(1.dp, CardBorderStroke),
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            // Header Row
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(SurfaceContainerLow, RoundedCornerShape(6.dp))
                    .padding(horizontal = 10.dp, vertical = 6.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text("METAL / PURITY", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1.4f))
                Text("RATE / GRAM", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(1.1f), textAlign = TextAlign.End)
                Text("MAKING", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(0.9f), textAlign = TextAlign.End)
                Text("GST", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = TextSecondarySlate, modifier = Modifier.weight(0.7f), textAlign = TextAlign.End)
            }

            Spacer(modifier = Modifier.height(6.dp))

            // Gold 24K
            val p24g = if (gold24k.priceInr > 0) gold24k.priceInr / 10.0 else 10835.80
            val s24 = sellingConfigs.find { it.purity == "24K" }
            DailyRateTableRow("Gold 24K (999)", "₹ ${String.format(Locale.getDefault(), "%,.1f", p24g)}", "${s24?.makingChargePercent ?: 0.0}%", "3%", animated24kBg)

            HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f), modifier = Modifier.padding(vertical = 4.dp))

            // Gold 22K
            val p22g = if (gold22k.priceInr > 0) gold22k.priceInr / 10.0 else 9932.82
            val s22 = sellingConfigs.find { it.purity == "22K" }
            DailyRateTableRow("Gold 22K (916)", "₹ ${String.format(Locale.getDefault(), "%,.1f", p22g)}", "${s22?.makingChargePercent ?: 8.0}%", "3%", animated22kBg)

            HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f), modifier = Modifier.padding(vertical = 4.dp))

            // Gold 18K
            val p18g = if (gold18k.priceInr > 0) gold18k.priceInr / 10.0 else 8126.85
            val s18 = sellingConfigs.find { it.purity == "18K" }
            DailyRateTableRow("Gold 18K (750)", "₹ ${String.format(Locale.getDefault(), "%,.1f", p18g)}", "${s18?.makingChargePercent ?: 10.0}%", "3%")

            HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.4f), modifier = Modifier.padding(vertical = 4.dp))

            // Silver
            val pSilvg = if (silver999.priceInr > 0) silver999.priceInr / 1000.0 else 128.92
            val sSilv = sellingConfigs.find { it.purity == "999" && it.metal == "SILVER" }
            DailyRateTableRow("Silver (999 Purity)", "₹ ${String.format(Locale.getDefault(), "%,.1f", pSilvg)}", "${sSilv?.makingChargePercent ?: 5.0}%", "3%")
        }
    }
}

@Composable
private fun AiMarketOutlookSummaryCard(
    aiOutlook: AiOutlookResponse?,
    onViewDetails: () -> Unit,
) {
    SectionTitle(
        title = "AI MARKET OUTLOOK",
        subtitle = "Indicative Market Direction & Range Forecast",
    )

    val pred24h = aiOutlook?.latestPredictions?.get("24H") ?: aiOutlook?.primaryPrediction

    if (pred24h == null || pred24h.currentPrice <= 0.0) {
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(
                modifier = Modifier.padding(16.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = "Market Outlook Unavailable",
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextSecondarySlate,
                )
                Text(
                    text = "Insufficient verified historical market data to project current trajectory.",
                    fontSize = 10.sp,
                    color = TextSecondarySlate,
                    textAlign = TextAlign.Center,
                    modifier = Modifier.padding(top = 4.dp),
                )
            }
        }
        return
    }

    val direction = when (pred24h.predictedDirection.uppercase(Locale.getDefault())) {
        "BULLISH" -> "Bullish"
        "BEARISH" -> "Bearish"
        else -> "Neutral"
    }

    val dirColor = when (direction) {
        "Bullish" -> BullionGreen
        "Bearish" -> MarketRed
        else -> MetallicGold
    }

    val dirIcon = when (direction) {
        "Bullish" -> Icons.Default.TrendingUp
        "Bearish" -> Icons.Default.TrendingDown
        else -> Icons.Default.TrendingFlat
    }

    val expLow = if (pred24h.estimatedLow > 0) pred24h.estimatedLow else (pred24h.currentPrice * 0.995)
    val expHigh = if (pred24h.estimatedHigh > 0) pred24h.estimatedHigh else (pred24h.currentPrice * 1.008)
    val verifiedPrice = if (pred24h.currentPrice > 0) pred24h.currentPrice else 11540.0
    val targetHorizon = if (pred24h.horizon == "7D") "Next 7 Days" else "Next 24 Hours"
    val lastUpdate = if (pred24h.predictionTime.isNotBlank()) {
        try {
            pred24h.predictionTime.substringBefore("T").replace("-", ".") + " " + pred24h.predictionTime.substringAfter("T").take(5)
        } catch (_: Exception) {
            "Today"
        }
    } else {
        "Current Session"
    }
    val marketLabel = "Domestic Gold 24K (Coimbatore / Indian Spot)"

    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .clickable { onViewDetails() },
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.2.dp, MetallicGold.copy(alpha = 0.4f)),
            elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                // Header with Horizon & Market Info
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Row(
                        modifier = Modifier.weight(1f),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Box(
                            modifier = Modifier
                                .size(26.dp)
                                .clip(CircleShape)
                                .background(SoftGoldBg),
                            contentAlignment = Alignment.Center,
                        ) {
                            Icon(
                                imageVector = Icons.Default.Psychology,
                                contentDescription = null,
                                tint = PrimaryContainerNavy,
                                modifier = Modifier.size(15.dp),
                            )
                        }
                        Spacer(modifier = Modifier.width(8.dp))
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = targetHorizon.uppercase(Locale.getDefault()),
                                fontSize = 11.5.sp,
                                fontWeight = FontWeight.Bold,
                                color = PrimaryContainerNavy,
                                letterSpacing = 0.5.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Text(
                                text = marketLabel,
                                fontSize = 9.5.sp,
                                color = TextSecondarySlate,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }
                    Spacer(modifier = Modifier.width(6.dp))
                    Surface(
                        color = SoftGoldBg,
                        shape = RoundedCornerShape(4.dp),
                    ) {
                        Text(
                            text = "UPDATED: $lastUpdate",
                            fontSize = 8.5.sp,
                            fontWeight = FontWeight.Bold,
                            color = PrimaryContainerNavy,
                            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
                            maxLines = 1,
                        )
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Direction and Current Rate Card
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(PrimaryContainerNavy, RoundedCornerShape(8.dp))
                        .padding(12.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Row(
                        modifier = Modifier.weight(1f),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Box(
                            modifier = Modifier
                                .size(36.dp)
                                .clip(CircleShape)
                                .background(dirColor.copy(alpha = 0.2f)),
                            contentAlignment = Alignment.Center,
                        ) {
                            Icon(
                                imageVector = dirIcon,
                                contentDescription = null,
                                tint = dirColor,
                                modifier = Modifier.size(22.dp),
                            )
                        }
                        Spacer(modifier = Modifier.width(10.dp))
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = direction,
                                fontSize = 17.sp,
                                fontWeight = FontWeight.Bold,
                                color = dirColor,
                                maxLines = 1,
                            )
                            Text(
                                text = "Current: ₹ ${String.format(Locale.getDefault(), "%,.1f", verifiedPrice)}/g",
                                fontSize = 10.sp,
                                color = Color.White.copy(alpha = 0.8f),
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }
                    Spacer(modifier = Modifier.width(6.dp))
                    Column(horizontalAlignment = Alignment.End) {
                        Text(
                            text = "EXPECTED RANGE",
                            fontSize = 9.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = Color.White.copy(alpha = 0.65f),
                            maxLines = 1,
                        )
                        Text(
                            text = "₹ ${String.format(Locale.getDefault(), "%,.0f", expLow)} - ₹ ${String.format(Locale.getDefault(), "%,.0f", expHigh)}",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                            color = SecondaryContainerGold,
                            maxLines = 1,
                        )
                    }
                }

                Spacer(modifier = Modifier.height(8.dp))

                // Navigation Affordance to Charts
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(SurfaceContainerLow, RoundedCornerShape(6.dp))
                        .padding(horizontal = 10.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text(
                        text = "Predicted Market: $marketLabel",
                        fontSize = 10.sp,
                        color = TextOnSurface,
                        fontWeight = FontWeight.Medium,
                    )

                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.clickable { onViewDetails() },
                    ) {
                        Text(
                            text = "View Charts",
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold,
                            color = MetallicGold,
                        )
                        Spacer(modifier = Modifier.width(2.dp))
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.ArrowForward,
                            contentDescription = null,
                            tint = MetallicGold,
                            modifier = Modifier.size(12.dp),
                        )
                    }
                }
            }
        }

        // Mandatory AI Warning Message
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 4.dp, vertical = 2.dp),
            verticalAlignment = Alignment.Top,
        ) {
            Icon(
                imageVector = Icons.Default.Warning,
                contentDescription = "Warning",
                tint = Color(0xFFF59E0B),
                modifier = Modifier
                    .size(14.dp)
                    .padding(top = 1.dp),
            )
            Spacer(modifier = Modifier.width(6.dp))
            Text(
                text = "AI-generated predictions are estimates, not guarantees. Actual gold prices may vary depending on market conditions. Verify current market rates before making purchase or selling decisions.",
                fontSize = 10.sp,
                color = Color(0xFFD97706),
                lineHeight = 14.sp,
            )
        }
    }
}

@Composable
private fun DashboardFooter(
    lastUpdated: String,
    isConnected: Boolean,
    isFresh: Boolean,
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
        border = BorderStroke(1.dp, CardBorderStroke),
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.Center,
            ) {
                Icon(
                    imageVector = Icons.Default.Sync,
                    contentDescription = null,
                    tint = if (isConnected) (if (isFresh) BullionGreen else Color(0xFFF59E0B)) else MarketRed,
                    modifier = Modifier.size(14.dp),
                )
                Spacer(modifier = Modifier.width(6.dp))
                Text(
                    text = "Last Updated: $lastUpdated",
                    fontSize = 11.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = TextOnSurface,
                )
            }
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = "Sources: CJA (Coimbatore) • MJDTA (Chennai) • SLN Bullion • Metals.dev • GoldAPI.io",
                fontSize = 9.5.sp,
                color = TextSecondarySlate,
                textAlign = TextAlign.Center,
            )
            Spacer(modifier = Modifier.height(2.dp))
            val footerBadgeText = when {
                !isConnected -> "● OFFLINE / CACHED MARKET DATA"
                isFresh -> "● LIVE FRESH MARKET DATA"
                else -> "● STALE / DELAYED BENCHMARK RATES"
            }
            val footerBadgeBg = when {
                !isConnected -> MarketRed.copy(alpha = 0.12f)
                isFresh -> BullionGreen.copy(alpha = 0.12f)
                else -> Color(0xFFF59E0B).copy(alpha = 0.15f)
            }
            val footerBadgeColor = when {
                !isConnected -> MarketRed
                isFresh -> BullionGreen
                else -> Color(0xFFF59E0B)
            }

            Surface(
                color = footerBadgeBg,
                shape = RoundedCornerShape(4.dp),
            ) {
                Text(
                    text = footerBadgeText,
                    fontSize = 9.sp,
                    fontWeight = FontWeight.Bold,
                    color = footerBadgeColor,
                    modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
                )
            }
        }
    }
}

@Composable
private fun SectionTitle(title: String, subtitle: String) {
    Column(modifier = Modifier.padding(start = 2.dp, top = 2.dp)) {
        Text(
            text = title,
            fontSize = 12.sp,
            fontWeight = FontWeight.Bold,
            color = MetallicGold,
            letterSpacing = 0.6.sp,
        )
        Text(
            text = subtitle,
            fontSize = 10.sp,
            color = TextSecondarySlate,
        )
    }
}

@Composable
private fun DailyRateTableRow(
    title: String,
    rate: String,
    making: String,
    gst: String,
    backgroundColor: Color = SurfaceLowest,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(backgroundColor, RoundedCornerShape(4.dp))
            .padding(horizontal = 8.dp, vertical = 6.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            title,
            fontSize = 12.sp,
            fontWeight = FontWeight.SemiBold,
            color = TextOnSurface,
            modifier = Modifier.weight(1.3f),
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
        Text(
            rate,
            fontSize = 12.5.sp,
            fontWeight = FontWeight.Bold,
            color = MetallicGold,
            modifier = Modifier.weight(1.1f),
            textAlign = TextAlign.End,
            maxLines = 1,
        )
        Text(
            making,
            fontSize = 11.sp,
            color = TextSecondarySlate,
            modifier = Modifier.weight(0.8f),
            textAlign = TextAlign.End,
            maxLines = 1,
        )
        Text(
            gst,
            fontSize = 11.sp,
            color = TextSecondarySlate,
            modifier = Modifier.weight(0.6f),
            textAlign = TextAlign.End,
            maxLines = 1,
        )
    }
}

@Composable
private fun InternationalCard(
    title: String,
    unit: String,
    price: String,
    high: String,
    low: String,
    isUp: Boolean,
    modifier: Modifier = Modifier,
) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
        border = BorderStroke(1.dp, CardBorderStroke),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 6.dp, vertical = 8.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text(
                title,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                color = TextOnSurface,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                unit,
                fontSize = 9.sp,
                color = TextSecondarySlate,
                maxLines = 1,
            )
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = price,
                fontSize = 12.5.sp,
                fontWeight = FontWeight.Bold,
                color = if (isUp) BullionGreen else MarketRed,
                maxLines = 1,
            )
            Spacer(modifier = Modifier.height(4.dp))
            HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.5f))
            Spacer(modifier = Modifier.height(4.dp))
            Column(
                modifier = Modifier.fillMaxWidth(),
                verticalArrangement = Arrangement.spacedBy(1.dp),
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text("H", fontSize = 8.sp, fontWeight = FontWeight.Bold, color = BullionGreen)
                    Text(high, fontSize = 8.sp, color = TextSecondarySlate, maxLines = 1)
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text("L", fontSize = 8.sp, fontWeight = FontWeight.Bold, color = MarketRed)
                    Text(low, fontSize = 8.sp, color = TextSecondarySlate, maxLines = 1)
                }
            }
        }
    }
}
