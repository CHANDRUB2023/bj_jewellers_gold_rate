# BJ JEWELLERS — Production R8 & ProGuard Optimization Rules

# 1. General Shrinking & Obfuscation Settings
-repackageclasses 'com.bjjewelllers.goldrate.obf'
-allowaccessmodification
-dontusemixedcaseclassnames
-verbose

# 2. Keep Attributes for Reflection & Serialization
-keepattributes Exceptions, InnerClasses, Signature, Deprecated, SourceFile, LineNumberTable, *Annotation*, EnclosingMethod

# 3. Retrofit 2
-dontwarn retrofit2.**
-keepattributes RuntimeVisibleAnnotations, RuntimeVisibleParameterAnnotations
-keepclassmembers,allowshrinking,allowobfuscation interface * {
    @retrofit2.http.* <methods>;
}
-keep,allowobfuscation,allowshrinking interface retrofit2.Call
-keep,allowobfuscation,allowshrinking class retrofit2.Response

# 4. Gson & Serialization Models
-keepattributes *Annotation*
-keepclassmembers class * {
    @com.google.gson.annotations.SerializedName <fields>;
    @com.google.gson.annotations.Expose <fields>;
}
-keep class com.bjjewelllers.goldrate.data.remote.** { *; }
-keep class com.bjjewelllers.goldrate.data.model.** { *; }

# 5. OkHttp3 and Okio
-dontwarn okhttp3.**
-dontwarn okio.**
-dontwarn javax.annotation.**
-dontwarn org.conscrypt.**
-keepnames class okhttp3.internal.publicsuffix.PublicSuffixDatabase
-keepclassmembers class * extends okhttp3.OkHttpClient {
    *;
}

# 6. Kotlin & Coroutines
-dontwarn kotlinx.coroutines.**
-keepnames class kotlinx.coroutines.internal.MainDispatcherFactory {}
-keepnames class kotlinx.coroutines.CoroutineExceptionHandler {}
-keepclassmembernames class kotlinx.coroutines.** {
    volatile <fields>;
}

# 7. Jetpack Compose
-dontwarn androidx.compose.**

# 8. Prevent Line Number Stripping for Crash Reporting
-renamesourcefileattribute SourceFile
-keepattributes SourceFile,LineNumberTable
