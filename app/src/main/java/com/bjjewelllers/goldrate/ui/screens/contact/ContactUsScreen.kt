package com.bjjewelllers.goldrate.ui.screens.contact

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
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
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentWidth
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Chat
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.Email
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.Navigation
import androidx.compose.material.icons.filled.Share
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bjjewelllers.goldrate.R
import com.bjjewelllers.goldrate.ui.theme.BullionGreen
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.PrimaryContainerNavy
import com.bjjewelllers.goldrate.ui.theme.ScaffoldBg
import com.bjjewelllers.goldrate.ui.theme.SecondaryContainerGold
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SurfaceContainerLow
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate

object BusinessDetails {
    const val COMPANY_NAME = "BJ JEWELLERS"
    const val TAGLINE = "Gold Ornaments Manufacturing"
    const val PHONE_1 = "+91 9994911233"
    const val PHONE_1_CLEAN = "919994911233"
    const val PHONE_2 = "+91 8825425541"
    const val PHONE_2_CLEAN = "918825425541"
    const val EMAIL = "chandrubpersonal@gmail.com"
    const val ADDRESS = "No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park, Coimbatore, Tamil Nadu, India"
    const val WHATSAPP_NUMBER = "918825425541"
    const val DEFAULT_WHATSAPP_MESSAGE = "Hello BJ JEWELLERS, I would like to enquire about gold rates and jewellery manufacturing."
}

fun launchWhatsApp(context: Context) {
    try {
        val encodedMsg = Uri.encode(BusinessDetails.DEFAULT_WHATSAPP_MESSAGE)
        val uri = Uri.parse("https://wa.me/${BusinessDetails.WHATSAPP_NUMBER}?text=$encodedMsg")
        val intent = Intent(Intent.ACTION_VIEW, uri)
        context.startActivity(intent)
    } catch (e: Exception) {
        Toast.makeText(context, "Could not open WhatsApp: ${e.message}", Toast.LENGTH_SHORT).show()
    }
}

fun launchCall(context: Context, phoneNumber: String) {
    try {
        val intent = Intent(Intent.ACTION_DIAL, Uri.parse("tel:${phoneNumber.replace(" ", "")}"))
        context.startActivity(intent)
    } catch (e: Exception) {
        Toast.makeText(context, "Could not launch dialer: ${e.message}", Toast.LENGTH_SHORT).show()
    }
}

fun launchEmail(context: Context) {
    try {
        val intent = Intent(Intent.ACTION_SENDTO).apply {
            data = Uri.parse("mailto:${BusinessDetails.EMAIL}")
            putExtra(Intent.EXTRA_SUBJECT, "Jewellery Manufacturing Enquiry - BJ JEWELLERS")
        }
        context.startActivity(intent)
    } catch (e: Exception) {
        Toast.makeText(context, "Could not launch email client", Toast.LENGTH_SHORT).show()
    }
}

fun launchMaps(context: Context) {
    try {
        val gmmIntentUri = Uri.parse("geo:0,0?q=${Uri.encode(BusinessDetails.ADDRESS)}")
        val mapIntent = Intent(Intent.ACTION_VIEW, gmmIntentUri).apply {
            setPackage("com.google.android.apps.maps")
        }
        if (mapIntent.resolveActivity(context.packageManager) != null) {
            context.startActivity(mapIntent)
        } else {
            // Browser / generic map fallback
            val webMapIntent = Intent(Intent.ACTION_VIEW, Uri.parse("https://www.google.com/maps/search/?api=1&query=${Uri.encode(BusinessDetails.ADDRESS)}"))
            context.startActivity(webMapIntent)
        }
    } catch (e: Exception) {
        Toast.makeText(context, "Could not launch maps", Toast.LENGTH_SHORT).show()
    }
}

fun shareBusinessDetails(context: Context) {
    val shareText = """
        *${BusinessDetails.COMPANY_NAME}*
        ${BusinessDetails.TAGLINE}
        
        📞 Phone: ${BusinessDetails.PHONE_1} / ${BusinessDetails.PHONE_2}
        💬 WhatsApp: +${BusinessDetails.WHATSAPP_NUMBER}
        ✉️ Email: ${BusinessDetails.EMAIL}
        📍 Unit: ${BusinessDetails.ADDRESS}
    """.trimIndent()

    val intent = Intent(Intent.ACTION_SEND).apply {
        type = "text/plain"
        putExtra(Intent.EXTRA_TEXT, shareText)
    }
    context.startActivity(Intent.createChooser(intent, "Share BJ JEWELLERS Contact"))
}

@Composable
fun ContactUsScreen() {
    val context = LocalContext.current

    fun copyToClipboard(label: String, text: String) {
        val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        val clip = ClipData.newPlainText(label, text)
        clipboard.setPrimaryClip(clip)
        Toast.makeText(context, "Copied: $text", Toast.LENGTH_SHORT).show()
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(ScaffoldBg),
        contentAlignment = Alignment.TopCenter,
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .wrapContentWidth(Alignment.CenterHorizontally)
                .widthIn(max = 640.dp)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
        // Business Header Card
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(16.dp),
            colors = CardDefaults.cardColors(containerColor = PrimaryContainerNavy),
            elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(20.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Image(
                    painter = painterResource(id = R.drawable.ic_bj_monogram),
                    contentDescription = "BJ Jewellers Logo",
                    modifier = Modifier
                        .size(64.dp)
                        .clip(RoundedCornerShape(12.dp)),
                )
                Spacer(modifier = Modifier.height(12.dp))
                Text(
                    text = BusinessDetails.COMPANY_NAME,
                    color = SecondaryContainerGold,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.sp,
                )
                Text(
                    text = BusinessDetails.TAGLINE,
                    color = Color.White.copy(alpha = 0.8f),
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Medium,
                )
                Spacer(modifier = Modifier.height(8.dp))
                Surface(
                    color = SoftGoldBg.copy(alpha = 0.2f),
                    shape = RoundedCornerShape(6.dp),
                ) {
                    Text(
                        text = "Coimbatore, Tamil Nadu",
                        color = SecondaryContainerGold,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                    )
                }
            }
        }

        // WhatsApp Direct Chat Callout
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .clickable { launchWhatsApp(context) },
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = BullionGreen.copy(alpha = 0.12f)),
            border = BorderStroke(1.dp, BullionGreen.copy(alpha = 0.4f)),
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier
                            .size(44.dp)
                            .clip(CircleShape)
                            .background(BullionGreen),
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.Chat,
                            contentDescription = "WhatsApp",
                            tint = Color.White,
                            modifier = Modifier.size(24.dp),
                        )
                    }
                    Spacer(modifier = Modifier.width(12.dp))
                    Column {
                        Text(
                            text = "WhatsApp Chat",
                            fontWeight = FontWeight.Bold,
                            color = TextOnSurface,
                            fontSize = 15.sp,
                        )
                        Text(
                            text = "+91 88254 25541 (Instant Enquiry)",
                            color = TextSecondarySlate,
                            fontSize = 12.sp,
                        )
                    }
                }
                Surface(
                    color = BullionGreen,
                    shape = RoundedCornerShape(6.dp),
                ) {
                    Text(
                        text = "CHAT",
                        color = Color.White,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(horizontal = 10.dp, vertical = 6.dp),
                    )
                }
            }
        }

        // Phone Numbers Section
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text(
                    text = "Direct Call Affordances",
                    fontWeight = FontWeight.Bold,
                    color = TextOnSurface,
                    fontSize = 14.sp,
                )
                Spacer(modifier = Modifier.height(12.dp))

                // Phone 1
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Row(
                        modifier = Modifier.weight(1f, fill = false),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(Icons.Default.Call, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(20.dp))
                        Spacer(modifier = Modifier.width(10.dp))
                        Column(modifier = Modifier.weight(1f, fill = false)) {
                            Text(text = "Phone Line 1", fontSize = 11.sp, color = TextSecondarySlate, maxLines = 1)
                            Text(text = BusinessDetails.PHONE_1, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, color = TextOnSurface, maxLines = 1)
                        }
                    }
                    Spacer(modifier = Modifier.width(6.dp))
                    Row {
                        IconButtonSmall(Icons.Default.ContentCopy) { copyToClipboard("Phone 1", BusinessDetails.PHONE_1) }
                        Spacer(modifier = Modifier.width(6.dp))
                        IconButtonSmall(Icons.Default.Call, isAction = true) { launchCall(context, BusinessDetails.PHONE_1) }
                    }
                }

                HorizontalDivider(modifier = Modifier.padding(vertical = 10.dp), color = CardBorderStroke.copy(alpha = 0.5f))

                // Phone 2
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Row(
                        modifier = Modifier.weight(1f, fill = false),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(Icons.Default.Call, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(20.dp))
                        Spacer(modifier = Modifier.width(10.dp))
                        Column(modifier = Modifier.weight(1f, fill = false)) {
                            Text(text = "Phone Line 2 (Manufacturing Desk)", fontSize = 11.sp, color = TextSecondarySlate, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            Text(text = BusinessDetails.PHONE_2, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, color = TextOnSurface, maxLines = 1)
                        }
                    }
                    Spacer(modifier = Modifier.width(6.dp))
                    Row {
                        IconButtonSmall(Icons.Default.ContentCopy) { copyToClipboard("Phone 2", BusinessDetails.PHONE_2) }
                        Spacer(modifier = Modifier.width(6.dp))
                        IconButtonSmall(Icons.Default.Call, isAction = true) { launchCall(context, BusinessDetails.PHONE_2) }
                    }
                }
            }
        }

        // Email Section
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Row(
                    modifier = Modifier.weight(1f, fill = false),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(Icons.Default.Email, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(20.dp))
                    Spacer(modifier = Modifier.width(10.dp))
                    Column(modifier = Modifier.weight(1f, fill = false)) {
                        Text(text = "Official Email", fontSize = 11.sp, color = TextSecondarySlate, maxLines = 1)
                        Text(text = BusinessDetails.EMAIL, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = TextOnSurface, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                }
                Spacer(modifier = Modifier.width(6.dp))
                Row {
                    IconButtonSmall(Icons.Default.ContentCopy) { copyToClipboard("Email", BusinessDetails.EMAIL) }
                    Spacer(modifier = Modifier.width(6.dp))
                    IconButtonSmall(Icons.Default.Email, isAction = true) { launchEmail(context) }
                }
            }
        }

        // Manufacturing Unit Location
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(16.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.LocationOn, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(20.dp))
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = "Manufacturing Unit Address",
                        fontWeight = FontWeight.Bold,
                        color = TextOnSurface,
                        fontSize = 14.sp,
                    )
                }
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = BusinessDetails.ADDRESS,
                    fontSize = 13.sp,
                    color = TextOnSurface,
                    lineHeight = 18.sp,
                )
                Spacer(modifier = Modifier.height(12.dp))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    OutlinedButton(
                        onClick = { copyToClipboard("Unit Address", BusinessDetails.ADDRESS) },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp),
                        border = BorderStroke(1.dp, MetallicGold),
                    ) {
                        Icon(Icons.Default.ContentCopy, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(16.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Copy Address", color = MetallicGold, fontSize = 12.sp)
                    }
                    Button(
                        onClick = { launchMaps(context) },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = PrimaryContainerNavy),
                    ) {
                        Icon(Icons.Default.Navigation, contentDescription = null, tint = SecondaryContainerGold, modifier = Modifier.size(16.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Open Maps", color = SecondaryContainerGold, fontSize = 12.sp)
                    }
                }
            }
        }

        // Share Card
        OutlinedButton(
            onClick = { shareBusinessDetails(context) },
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(10.dp),
            border = BorderStroke(1.dp, CardBorderStroke),
            colors = ButtonDefaults.outlinedButtonColors(containerColor = SurfaceLowest),
        ) {
            Icon(Icons.Default.Share, contentDescription = null, tint = TextOnSurface, modifier = Modifier.size(18.dp))
            Spacer(modifier = Modifier.width(8.dp))
            Text("Share Business Card Details", color = TextOnSurface, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
        }

        Spacer(modifier = Modifier.height(32.dp))
    }
}
}

@Composable
private fun IconButtonSmall(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    isAction: Boolean = false,
    onClick: () -> Unit,
) {
    Box(
        modifier = Modifier
            .size(44.dp)
            .clickable { onClick() },
        contentAlignment = Alignment.Center,
    ) {
        Surface(
            modifier = Modifier.size(36.dp),
            color = if (isAction) SoftGoldBg else SurfaceContainerLow,
            shape = RoundedCornerShape(8.dp),
        ) {
            Box(contentAlignment = Alignment.Center) {
                Icon(
                    imageVector = icon,
                    contentDescription = null,
                    tint = if (isAction) MetallicGold else TextSecondarySlate,
                    modifier = Modifier.size(18.dp),
                )
            }
        }
    }
}
