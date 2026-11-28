package com.bjjewelllers.goldrate.ui.screens.about

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTransformGestures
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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentWidth
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.OpenInNew
import androidx.compose.material.icons.filled.Business
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Email
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.OpenInBrowser
import androidx.compose.material.icons.filled.Security
import androidx.compose.material.icons.filled.Verified
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.bjjewelllers.goldrate.R
import com.bjjewelllers.goldrate.data.repository.BullionRepository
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

@Composable
fun AboutBjJewellersScreen() {
    val context = LocalContext.current
    val profile by BullionRepository.businessProfileFlow.collectAsState()
    var showCertificateDialog by remember { mutableStateOf(false) }

    val packageInfo = remember {
        try {
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.TIRAMISU) {
                context.packageManager.getPackageInfo(context.packageName, android.content.pm.PackageManager.PackageInfoFlags.of(0))
            } else {
                @Suppress("DEPRECATION")
                context.packageManager.getPackageInfo(context.packageName, 0)
            }
        } catch (e: Exception) {
            null
        }
    }
    val appVersionName = packageInfo?.versionName ?: "1.0.3"
    val appVersionCode = if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.P) {
        packageInfo?.longVersionCode?.toInt() ?: 4
    } else {
        @Suppress("DEPRECATION")
        packageInfo?.versionCode ?: 4
    }

    val brandName = profile?.brandName ?: "BJ JEWELLERS"
    val registeredName = profile?.registeredName ?: "BALAMURUGAN JEWEL MANUFACTURERS"
    val businessType = profile?.businessType ?: "Gold Ornaments Manufacturers"
    val establishedYear = profile?.establishedYear ?: 2010
    val enterpriseClassification = profile?.enterpriseClassification ?: "Micro Enterprise"
    val majorActivity = profile?.majorActivity ?: "Manufacturing"
    val udyamNumber = profile?.udyamRegistrationNumber ?: "UDYAM-TN-03-0020333"
    val nicCode = profile?.nicCode ?: "32111"
    val industry = profile?.industry ?: "Jewellery Manufacturing"
    val address = profile?.address ?: "No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park, Coimbatore, Tamil Nadu, India"
    val phone1 = profile?.phone1 ?: "+91 9994911233"
    val phone2 = profile?.phone2 ?: "+91 8825425541"
    val email = profile?.email ?: "chandrubpersonal@gmail.com"
    val whatsapp = profile?.whatsapp ?: "+91 8825425541"
    val udyamUrl = profile?.officialUdyamUrl ?: "https://udyamregistration.gov.in/"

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
                .padding(horizontal = 14.dp, vertical = 10.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
        // Business Header Banner
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = PrimaryContainerNavy),
            border = BorderStroke(1.dp, CardBorderStroke),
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
                        .size(68.dp)
                        .clip(RoundedCornerShape(14.dp)),
                )
                Spacer(modifier = Modifier.height(10.dp))
                Text(
                    text = brandName,
                    fontSize = 22.sp,
                    fontWeight = FontWeight.Bold,
                    color = SecondaryContainerGold,
                    letterSpacing = 2.sp,
                )
                Text(
                    text = businessType,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Medium,
                    color = Color.White.copy(alpha = 0.9f),
                )
                Text(
                    text = "Established in $establishedYear • Coimbatore, Tamil Nadu",
                    fontSize = 11.sp,
                    color = Color.White.copy(alpha = 0.7f),
                )
                Spacer(modifier = Modifier.height(10.dp))
                Surface(
                    color = SoftGoldBg,
                    shape = RoundedCornerShape(20.dp),
                ) {
                    Text(
                        text = "REGISTERED ENTERPRISE: $registeredName",
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        color = MetallicGold,
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp),
                        textAlign = TextAlign.Center,
                    )
                }
            }
        }

        // Business Description Card
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Text(
                    text = "ABOUT OUR ENTERPRISE",
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    color = MetallicGold,
                    letterSpacing = 1.sp,
                )
                Spacer(modifier = Modifier.height(6.dp))
                Text(
                    text = "BJ JEWELLERS represents a specialized gold ornaments manufacturing business operating under registered enterprise BALAMURUGAN JEWEL MANUFACTURERS, based in Coimbatore, Tamil Nadu, with operations commencing in 2010. We craft authentic 22K and 18K gold jewellery with precision and certified purity.",
                    fontSize = 12.sp,
                    color = TextOnSurface,
                    lineHeight = 18.sp,
                )
            }
        }

        // MSME Udyam Registration & Certification Card
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            imageVector = Icons.Default.Security,
                            contentDescription = null,
                            tint = BullionGreen,
                            modifier = Modifier.size(20.dp),
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Column {
                            Text(
                                text = "GOVERNMENT OF INDIA",
                                fontSize = 9.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextSecondarySlate,
                                letterSpacing = 1.sp,
                            )
                            Text(
                                text = "MSME Udyam Registration",
                                fontSize = 14.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextOnSurface,
                            )
                        }
                    }

                    Surface(
                        color = BullionGreen.copy(alpha = 0.15f),
                        shape = RoundedCornerShape(6.dp),
                    ) {
                        Text(
                            text = enterpriseClassification.uppercase(),
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold,
                            color = BullionGreen,
                            modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp),
                        )
                    }
                }

                Spacer(modifier = Modifier.height(12.dp))
                HorizontalDivider(color = SurfaceContainerLow)
                Spacer(modifier = Modifier.height(10.dp))

                CertificateInfoRow(label = "Enterprise Name", value = registeredName)
                CertificateInfoRow(label = "Registration Number", value = udyamNumber)
                CertificateInfoRow(label = "Enterprise Type", value = "$enterpriseClassification • $majorActivity")
                CertificateInfoRow(label = "Date of Incorporation", value = "01/04/2010")
                CertificateInfoRow(label = "Commencement of Business", value = "01/04/2010")
                CertificateInfoRow(label = "Date of Udyam Registration", value = "19/01/2021")
                CertificateInfoRow(label = "National Industry Code (NIC)", value = "$nicCode — $industry")

                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = "Note: Enterprise classification as per Udyam registration record. Exact registration number subject to original certificate confirmation.",
                    fontSize = 10.sp,
                    color = TextSecondarySlate,
                    lineHeight = 14.sp,
                )

                Spacer(modifier = Modifier.height(14.dp))

                // Actions: View Certificate & Verify on Official Portal
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    Button(
                        onClick = { showCertificateDialog = true },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = PrimaryContainerNavy),
                        border = BorderStroke(1.dp, MetallicGold),
                    ) {
                        Icon(
                            imageVector = Icons.Default.Visibility,
                            contentDescription = null,
                            tint = MetallicGold,
                            modifier = Modifier.size(16.dp),
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(text = "View Certificate", fontSize = 11.sp, color = MetallicGold, fontWeight = FontWeight.Bold)
                    }

                    Button(
                        onClick = {
                            val intent = Intent(Intent.ACTION_VIEW, Uri.parse(udyamUrl))
                            context.startActivity(intent)
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = SoftGoldBg),
                    ) {
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.OpenInNew,
                            contentDescription = null,
                            tint = MetallicGold,
                            modifier = Modifier.size(16.dp),
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(text = "Verify Udyam", fontSize = 11.sp, color = MetallicGold, fontWeight = FontWeight.Bold)
                    }
                }
            }
        }

        // Manufacturing Unit Location Card
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Default.LocationOn,
                        contentDescription = null,
                        tint = MetallicGold,
                        modifier = Modifier.size(18.dp),
                    )
                    Spacer(modifier = Modifier.width(6.dp))
                    Text(
                        text = "MANUFACTURING UNIT",
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        color = MetallicGold,
                        letterSpacing = 1.sp,
                    )
                }

                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = address,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = TextOnSurface,
                    lineHeight = 18.sp,
                )

                Spacer(modifier = Modifier.height(10.dp))
                Button(
                    onClick = {
                        val gmmIntentUri = Uri.parse("geo:0,0?q=" + Uri.encode("Sukrawarpettai, Gandhi Park, Coimbatore, Tamil Nadu"))
                        val mapIntent = Intent(Intent.ACTION_VIEW, gmmIntentUri)
                        mapIntent.setPackage("com.google.android.apps.maps")
                        try {
                            context.startActivity(mapIntent)
                        } catch (e: Exception) {
                            val webMap = Intent(Intent.ACTION_VIEW, Uri.parse("https://maps.google.com/?q=" + Uri.encode("Sukrawarpettai, Gandhi Park, Coimbatore, Tamil Nadu")))
                            context.startActivity(webMap)
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(8.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = SoftGoldBg),
                ) {
                    Icon(imageVector = Icons.Default.LocationOn, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(16.dp))
                    Spacer(modifier = Modifier.width(6.dp))
                    Text(text = "Open Manufacturing Location in Maps", fontSize = 11.sp, color = MetallicGold, fontWeight = FontWeight.Bold)
                }
            }
        }

        // Direct Contact Affordances
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Text(
                    text = "DESK CONTACTS",
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    color = MetallicGold,
                    letterSpacing = 1.sp,
                )
                Spacer(modifier = Modifier.height(8.dp))

                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Button(
                            onClick = {
                                val intent = Intent(Intent.ACTION_DIAL, Uri.parse("tel:$phone1"))
                                context.startActivity(intent)
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = SoftGoldBg),
                        ) {
                            Icon(imageVector = Icons.Default.Call, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(14.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(text = "Line 1", fontSize = 11.sp, color = MetallicGold)
                        }

                        Button(
                            onClick = {
                                val intent = Intent(Intent.ACTION_DIAL, Uri.parse("tel:$phone2"))
                                context.startActivity(intent)
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = SoftGoldBg),
                        ) {
                            Icon(imageVector = Icons.Default.Call, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(14.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(text = "Line 2", fontSize = 11.sp, color = MetallicGold)
                        }
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Button(
                            onClick = {
                                val intent = Intent(Intent.ACTION_SENDTO, Uri.parse("mailto:$email"))
                                intent.putExtra(Intent.EXTRA_SUBJECT, "Jewellery Manufacturing & Gold Rate Enquiry")
                                context.startActivity(intent)
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = SoftGoldBg),
                        ) {
                            Icon(imageVector = Icons.Default.Email, contentDescription = null, tint = MetallicGold, modifier = Modifier.size(14.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(text = "Email", fontSize = 11.sp, color = MetallicGold)
                        }

                        Button(
                            onClick = {
                                val textMsg = Uri.encode("Hello BJ JEWELLERS, I would like to enquire about gold rates and jewellery manufacturing.")
                                val uri = Uri.parse("https://wa.me/918825425541?text=$textMsg")
                                val intent = Intent(Intent.ACTION_VIEW, uri)
                                context.startActivity(intent)
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = BullionGreen),
                        ) {
                            Text(text = "WhatsApp", fontSize = 11.sp, color = Color.White, fontWeight = FontWeight.Bold)
                        }
                    }
                }
            }
        }

        // Application Information Footer
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(14.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = "BJ JEWELLERS Gold Rate Monitoring Application",
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextOnSurface,
                )
                Text(
                    text = "Version $appVersionName (Build $appVersionCode) • Coimbatore Hub",
                    fontSize = 10.sp,
                    color = TextSecondarySlate,
                )
            }
        }

        Spacer(modifier = Modifier.height(32.dp))
    }
}

    // Full Screen Zoomable MSME Certificate Dialog
    if (showCertificateDialog) {
        Dialog(
            onDismissRequest = { showCertificateDialog = false },
            properties = DialogProperties(usePlatformDefaultWidth = false, decorFitsSystemWindows = false),
        ) {
            var scale by remember { mutableFloatStateOf(1f) }
            var offsetX by remember { mutableFloatStateOf(0f) }
            var offsetY by remember { mutableFloatStateOf(0f) }

            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color.Black.copy(alpha = 0.95f)),
            ) {
                // Header with Close Button
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .statusBarsPadding()
                        .padding(16.dp)
                        .align(Alignment.TopCenter),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column {
                        Text(
                            text = "MSME UDYAM CERTIFICATE",
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Bold,
                            color = MetallicGold,
                        )
                        Text(
                            text = "Privacy-Redacted Official Display Copy",
                            fontSize = 11.sp,
                            color = Color.White.copy(alpha = 0.7f),
                        )
                    }

                    IconButton(
                        onClick = { showCertificateDialog = false },
                        modifier = Modifier.size(36.dp),
                    ) {
                        Icon(imageVector = Icons.Default.Close, contentDescription = "Close", tint = Color.White)
                    }
                }

                // High-Fidelity Certificate View with Zoom & Pan
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(top = 70.dp, bottom = 20.dp, start = 16.dp, end = 16.dp)
                        .pointerInput(Unit) {
                            detectTransformGestures { _, pan, zoom, _ ->
                                scale = (scale * zoom).coerceIn(1f, 4f)
                                offsetX += pan.x
                                offsetY += pan.y
                            }
                        },
                    contentAlignment = Alignment.Center,
                ) {
                    Card(
                        modifier = Modifier
                            .fillMaxWidth()
                            .graphicsLayer(
                                scaleX = scale,
                                scaleY = scale,
                                translationX = offsetX,
                                translationY = offsetY,
                            ),
                        shape = RoundedCornerShape(10.dp),
                        colors = CardDefaults.cardColors(containerColor = Color(0xFFFCFDFE)),
                        border = BorderStroke(2.dp, Color(0xFFD4AF37)),
                    ) {
                        Column(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(18.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                        ) {
                            Text(
                                text = "GOVERNMENT OF INDIA",
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Bold,
                                color = Color(0xFF1E293B),
                                letterSpacing = 1.sp,
                            )
                            Text(
                                text = "MINISTRY OF MICRO, SMALL & MEDIUM ENTERPRISES",
                                fontSize = 10.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = Color(0xFF475569),
                                textAlign = TextAlign.Center,
                            )
                            Spacer(modifier = Modifier.height(4.dp))
                            Text(
                                text = "UDYAM REGISTRATION CERTIFICATE",
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = Color(0xFF0F172A),
                                textAlign = TextAlign.Center,
                            )

                            Spacer(modifier = Modifier.height(10.dp))
                            HorizontalDivider(color = Color(0xFFCBD5E1))
                            Spacer(modifier = Modifier.height(10.dp))

                            CertificateItem(label = "UDYAM REGISTRATION NUMBER", value = udyamNumber)
                            CertificateItem(label = "NAME OF ENTERPRISE", value = registeredName)
                            CertificateItem(label = "TYPE OF ENTERPRISE", value = "$enterpriseClassification ($majorActivity)")
                            CertificateItem(label = "DATE OF INCORPORATION", value = "01/04/2010")
                            CertificateItem(label = "COMMENCEMENT OF PRODUCTION", value = "01/04/2010")
                            CertificateItem(label = "DATE OF UDYAM REGISTRATION", value = "19/01/2021")
                            CertificateItem(label = "NATIONAL INDUSTRY CLASSIFICATION (NIC)", value = "32111 - Manufacture of jewellery")
                            CertificateItem(label = "LOCATION OF UNIT", value = "No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park, Coimbatore, Tamil Nadu, 641001")

                            Spacer(modifier = Modifier.height(10.dp))
                            HorizontalDivider(color = Color(0xFFCBD5E1))
                            Spacer(modifier = Modifier.height(8.dp))

                            Text(
                                text = "DISCLAIMER: Privacy-Redacted display copy. Personal Aadhaar, bank details, and social category are obscured for public privacy.",
                                fontSize = 9.sp,
                                color = Color(0xFF64748B),
                                textAlign = TextAlign.Center,
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun CertificateInfoRow(label: String, value: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 3.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Text(text = label, fontSize = 11.sp, color = TextSecondarySlate, modifier = Modifier.weight(1f))
        Text(
            text = value,
            fontSize = 11.sp,
            fontWeight = FontWeight.SemiBold,
            color = TextOnSurface,
            modifier = Modifier.weight(1.3f),
            textAlign = TextAlign.End,
        )
    }
}

@Composable
private fun CertificateItem(label: String, value: String) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 3.dp),
    ) {
        Text(text = label, fontSize = 9.sp, fontWeight = FontWeight.Bold, color = Color(0xFF64748B))
        Text(text = value, fontSize = 11.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF0F172A))
    }
}
