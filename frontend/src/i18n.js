import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

const resources = {
  en: {
    translation: {
      // Header
      "appName": "AI Knowledge Vault",
      "getStarted": "Get Started",
      "logout": "Logout",
      "hi": "Hi",
      
      // Landing Page
      "tagline": "Your Personal AI Knowledge Assistant",
      "heroTitle1": "Transform Your Documents",
      "heroTitle2": "Into Smart Answers",
      "heroDesc": "Upload your documents, PDFs, and notes. Ask questions in natural language. Get instant, accurate answers powered by advanced AI.",
      "startFreeTrial": "Start Free Trial",
      
      // How It Works
      "howItWorks": "How It Works",
      "uploadDocs": "Upload Documents",
      "uploadDocsDesc": "Upload PDFs, Word documents, or text files. Our AI processes and indexes your content instantly.",
      "askQuestions": "Ask Questions",
      "askQuestionsDesc": "Type your questions in natural language. The AI understands context and finds relevant information.",
      "getInsights": "Get Insights",
      "getInsightsDesc": "Receive accurate, contextual answers with source citations from your documents.",
      
      // Benefits
      "whyChoose": "Why Choose AI Knowledge Vault?",
      "privateSecure": "Private & Secure",
      "privateSecureDesc": "Your data is encrypted and stored securely. Only you have access.",
      "lightningFast": "Lightning Fast",
      "lightningFastDesc": "Get answers in seconds, not hours. AI processes thousands of pages instantly.",
      "multipleFormats": "Multiple Formats",
      "multipleFormatsDesc": "Support for PDF, Word, text files, and more coming soon.",
      "naturalLanguage": "Natural Language",
      "naturalLanguageDesc": "Ask questions like you would to a colleague. No complex queries needed.",
      "usageAnalytics": "Usage Analytics",
      "usageAnalyticsDesc": "Track your queries and see how you use your knowledge vault.",
      "smartAI": "Smart AI",
      "smartAIDesc": "Powered by advanced language models for accurate, contextual responses.",
      
      // CTA
      "readyToUnlock": "Ready to unlock your knowledge?",
      "startOrganizing": "Start organizing and querying your documents with AI today.",
      "getStartedFree": "Get Started Free",
      
      // Auth Dialog
      "welcome": "Welcome",
      "loginOrCreate": "Login or create an account to get started",
      "login": "Login",
      "register": "Register",
      "email": "Email",
      "password": "Password",
      "fullName": "Full Name",
      "loggingIn": "Logging in...",
      "creatingAccount": "Creating account...",
      "createAccount": "Create Account",
      
      // Dashboard
      "totalDocuments": "Total Documents",
      "totalQueries": "Total Queries",
      "storageUsed": "Storage Used",
      "query": "Query",
      "documents": "Documents",
      "history": "History",
      "askYourDocuments": "Ask Your Documents",
      "askQuestionPlaceholder": "Ask a question about your documents...",
      "ask": "Ask",
      "searching": "Searching...",
      "uploadFirst": "Please upload documents first to start querying.",
      "sources": "Sources",
      "myDocuments": "My Documents",
      "upload": "Upload",
      "uploading": "Uploading...",
      "noDocuments": "No documents yet. Upload your first document to get started.",
      "chunks": "chunks",
      "queryHistory": "Query History",
      "noQueries": "No queries yet. Start asking questions!",
      "question": "Question",
      "answer": "Answer",
      
      // Toast Messages
      "welcomeBack": "Welcome back!",
      "loginFailed": "Login failed",
      "accountCreated": "Account created successfully!",
      "registrationFailed": "Registration failed",
      "documentUploaded": "Document uploaded successfully!",
      "uploadFailed": "Upload failed",
      "documentDeleted": "Document deleted",
      "deleteFailed": "Failed to delete document",
      "queryFailed": "Query failed",
      "loadDataFailed": "Failed to load data"
    }
  },
  tr: {
    translation: {
      // Header
      "appName": "AI Bilgi Kasası",
      "getStarted": "Başlayın",
      "logout": "Çıkış",
      "hi": "Merhaba",
      
      // Landing Page
      "tagline": "Kişisel AI Bilgi Asistanınız",
      "heroTitle1": "Belgelerinizi",
      "heroTitle2": "Akıllı Yanıtlara Dönüştürün",
      "heroDesc": "Belgelerinizi, PDF'lerinizi ve notlarınızı yükleyin. Doğal dilde sorular sorun. Gelişmiş AI ile anında doğru yanıtlar alın.",
      "startFreeTrial": "Ücretsiz Deneyin",
      
      // How It Works
      "howItWorks": "Nasıl Çalışır",
      "uploadDocs": "Belge Yükleyin",
      "uploadDocsDesc": "PDF, Word belgeleri veya metin dosyaları yükleyin. AI'ımız içeriğinizi anında işler ve indeksler.",
      "askQuestions": "Soru Sorun",
      "askQuestionsDesc": "Sorularınızı doğal dilde yazın. AI bağlamı anlar ve ilgili bilgileri bulur.",
      "getInsights": "Bilgi Edinin",
      "getInsightsDesc": "Belgelerinizden kaynak alıntılarıyla birlikte doğru, bağlamsal yanıtlar alın.",
      
      // Benefits
      "whyChoose": "Neden AI Bilgi Kasası?",
      "privateSecure": "Özel ve Güvenli",
      "privateSecureDesc": "Verileriniz şifrelenmiş ve güvenli şekilde saklanır. Sadece siz erişebilirsiniz.",
      "lightningFast": "Çok Hızlı",
      "lightningFastDesc": "Saatler değil, saniyeler içinde yanıt alın. AI binlerce sayfayı anında işler.",
      "multipleFormats": "Çoklu Format",
      "multipleFormatsDesc": "PDF, Word, metin dosyaları desteği. Yakında daha fazlası.",
      "naturalLanguage": "Doğal Dil",
      "naturalLanguageDesc": "Bir meslektaşınıza sorar gibi soru sorun. Karmaşık sorgulara gerek yok.",
      "usageAnalytics": "Kullanım İstatistikleri",
      "usageAnalyticsDesc": "Sorgularınızı takip edin ve bilgi kasanızı nasıl kullandığınızı görün.",
      "smartAI": "Akıllı AI",
      "smartAIDesc": "Doğru, bağlamsal yanıtlar için gelişmiş dil modelleriyle güçlendirilmiştir.",
      
      // CTA
      "readyToUnlock": "Bilginizin kilidini açmaya hazır mısınız?",
      "startOrganizing": "Bugün belgelerinizi AI ile düzenlemeye ve sorgulamaya başlayın.",
      "getStartedFree": "Ücretsiz Başlayın",
      
      // Auth Dialog
      "welcome": "Hoş Geldiniz",
      "loginOrCreate": "Başlamak için giriş yapın veya hesap oluşturun",
      "login": "Giriş",
      "register": "Kayıt Ol",
      "email": "E-posta",
      "password": "Şifre",
      "fullName": "Ad Soyad",
      "loggingIn": "Giriş yapılıyor...",
      "creatingAccount": "Hesap oluşturuluyor...",
      "createAccount": "Hesap Oluştur",
      
      // Dashboard
      "totalDocuments": "Toplam Belge",
      "totalQueries": "Toplam Sorgu",
      "storageUsed": "Kullanılan Alan",
      "query": "Sorgu",
      "documents": "Belgeler",
      "history": "Geçmiş",
      "askYourDocuments": "Belgelerinize Sorun",
      "askQuestionPlaceholder": "Belgeleriniz hakkında bir soru sorun...",
      "ask": "Sor",
      "searching": "Aranıyor...",
      "uploadFirst": "Sorgulamaya başlamak için lütfen önce belge yükleyin.",
      "sources": "Kaynaklar",
      "myDocuments": "Belgelerim",
      "upload": "Yükle",
      "uploading": "Yükleniyor...",
      "noDocuments": "Henüz belge yok. Başlamak için ilk belgenizi yükleyin.",
      "chunks": "parça",
      "queryHistory": "Sorgu Geçmişi",
      "noQueries": "Henüz sorgu yok. Soru sormaya başlayın!",
      "question": "Soru",
      "answer": "Cevap",
      
      // Toast Messages
      "welcomeBack": "Tekrar hoş geldiniz!",
      "loginFailed": "Giriş başarısız",
      "accountCreated": "Hesap başarıyla oluşturuldu!",
      "registrationFailed": "Kayıt başarısız",
      "documentUploaded": "Belge başarıyla yüklendi!",
      "uploadFailed": "Yükleme başarısız",
      "documentDeleted": "Belge silindi",
      "deleteFailed": "Belge silinemedi",
      "queryFailed": "Sorgu başarısız",
      "loadDataFailed": "Veri yüklenemedi"
    }
  }
};

i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: localStorage.getItem('language') || 'en',
    fallbackLng: 'en',
    interpolation: {
      escapeValue: false
    }
  });

export default i18n;