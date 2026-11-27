package com.bjjewelllers.goldrate.data.local

import android.util.Base64
import com.bjjewelllers.goldrate.data.remote.UpdateManifestDto
import org.json.JSONObject
import java.security.KeyFactory
import java.security.PublicKey
import java.security.Signature
import java.security.spec.X509EncodedKeySpec

object UpdateVerifier {

    // Official production public key of BALAMURUGAN JEWEL MANUFACTURERS Update Authority
    // Private key is strictly retained on the secure server/build infrastructure
    private const val UPDATE_PUBLIC_KEY_PEM =
        "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAmsGhZhXH7y8Za7aYgH4F" +
        "utUBl1qefPTimbQ55m2xgqyq6SZPFZPocYFdmlmXB1rCwbLaotd3n+vFhViqPAMt" +
        "S7Vh27Wj3rCtnjP4TsW2MWp4Ts17xrGMVm2tLrQc6m437MWJAWJHeyCT+/QLOzEp" +
        "pOKwSYUnkqButbR9ODwYRfYTh5noTfE99kQOytBrz9idMsnRmRIMtfdtaUnUmf1S" +
        "V9mgBbnWeLeKiEJFswsKa5uPnrtxL1dCBJCjrSrnEGYyJSqu0FA7Upp90yfz6Fa5" +
        "9yKw+ztjFF0yS9Le+yWTObCXO4H1j3A5Z4QJiq/prC7LCUe26XN+rzIVeZD6Gmrn" +
        "nQIDAQAB"

    private fun getPublicKey(): PublicKey {
        val keyBytes = Base64.decode(UPDATE_PUBLIC_KEY_PEM, Base64.DEFAULT)
        val spec = X509EncodedKeySpec(keyBytes)
        val kf = KeyFactory.getInstance("RSA")
        return kf.generatePublic(spec)
    }

    fun verifyManifestSignature(manifest: UpdateManifestDto): Boolean {
        return try {
            val sigB64 = manifest.manifestSignature
            if (sigB64.isBlank()) return false

            // Canonical JSON reconstruction matching server sorting: sort_keys=True, separators=(',', ':')
            val canonical = JSONObject().apply {
                put("apk_sha256", manifest.apkSha256)
                put("apk_size_bytes", manifest.apkSizeBytes)
                put("is_critical", manifest.isCritical)
                put("min_supported_version", 1)
                put("package_name", "com.bjjewelllers.goldrate")
                put("signing_cert_fingerprint", manifest.signingCertFingerprint)
                put("version_code", manifest.latestVersionCode)
                put("version_name", manifest.latestVersionName)
            }

            // Deterministic canonical string
            val canonicalString = "{\"apk_sha256\":\"${manifest.apkSha256}\"," +
                "\"apk_size_bytes\":${manifest.apkSizeBytes}," +
                "\"is_critical\":${manifest.isCritical}," +
                "\"min_supported_version\":1," +
                "\"package_name\":\"com.bjjewelllers.goldrate\"," +
                "\"signing_cert_fingerprint\":\"${manifest.signingCertFingerprint}\"," +
                "\"version_code\":${manifest.latestVersionCode}," +
                "\"version_name\":\"${manifest.latestVersionName}\"}"

            val publicKey = getPublicKey()
            val verifier = Signature.getInstance("SHA256withRSA").apply {
                initVerify(publicKey)
                update(canonicalString.toByteArray(Charsets.UTF_8))
            }

            val sigBytes = Base64.decode(sigB64, Base64.DEFAULT)
            verifier.verify(sigBytes)
        } catch (e: Exception) {
            false
        }
    }
}
