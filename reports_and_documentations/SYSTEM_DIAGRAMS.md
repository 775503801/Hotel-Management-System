# 🖼️ المخططات المعمارية والأمنية للنظام
## Secure Architecture & System Diagrams

هذا الملف يحتوي على المخططات الرسمية المطلوبة للمرحلة الثانية (Secure Design)، مصممة باستخدام **Mermaid.js** لتظهر بشكل احترافي ومباشر على GitHub.

---

## 1. مخطط البنية الكلية (High-Level Architecture)
يتبع هذا المخطط مبدأ **Defense in Depth** (الدفاع عن قرب) وتوزيع الطبقات.

```mermaid
graph TD
    subgraph "External Layer (Untrusted)"
        A["🌐 Internet Users (Admin/Staff/Guests)"]
    end

    subgraph "DMZ Layer (Security Boundary)"
        B["🛡️ WAF / Reverse Proxy (Nginx)"]
        C["🔒 SSL/TLS Termination"]
    end

    subgraph "Application Layer (Presentation & Business Logic)"
        D["💻 Web Interface (Flask/Jinja2)"]
        E["📱 REST API (Flask/JWT)"]
        F["⚙️ Business Logic (Blueprints)"]
    end

    subgraph "Security Execution Layer"
        G["🔑 Auth Service (OTP/2FA/PBKDF2)"]
        H["🔐 Encryption Engine (AES-256 Fernet)"]
        I["📝 Audit Logger"]
    end

    subgraph "Data Layer (Trusted Zone)"
        J[("🗄️ Database (PostgreSQL/SQLite)")]
        K["☁️ Secure Cloud Backups"]
    end

    %% Flow connections
    A -->|HTTPS/TLS 1.3| B
    B --> C
    C -->|Secure Traffic| D
    C -->|API Requests| E
    D <--> F
    E <--> F
    F <--> G
    F <--> H
    F --> I
    F <--> J
    J <--> K

    %% Styling
    style B fill:#f1c40f,stroke:#f39c12,stroke-width:2px;
    style G fill:#e74c3c,stroke:#c0392b,color:#fff;
    style H fill:#e74c3c,stroke:#c0392b,color:#fff;
    style J fill:#2ecc71,stroke:#27ae60,color:#fff;
```

---

## 2. مخطط تدفق البيانات (Data Flow Diagram - DFD)
تتبع حركة البيانات الحساسة (PII) ونقاط التشفير (Encryption/Decryption).

```mermaid
flowchart LR
    subgraph "Input Source"
        U["👤 Customer / Admin"]
    end

    subgraph "Processing Hub"
        P["🛡️ Input Sanitization"]
        V["✅ Integrity Check (Schema Validation)"]
        A["🔐 Authentication (JWT/OTP)"]
    end

    subgraph "Encryption Pipeline"
        E["🔒 Fernet Engine (AES-256)"]
        K{{"🔑 Secret Key Management"}}
    end

    subgraph "Storage"
        DB[("🗄️ Encrypted Database")]
    end

    %% Data Flow
    U -- "Sensitive Data (ID/Phone)" --> P
    P --> V
    V --> A
    A -- "Secure Channel" --> E
    K -.-> E
    E -- "Encrypted String" --> DB
    DB -- "Ciphertext" --> E
    E -- "Decrypted Info" --> U

    %% Highlights
    style E fill:#3498db,stroke:#2980b9,color:#fff;
    style DB fill:#2c3e50,stroke:#d35400,color:#fff;
```

---

## 3. هندسة أمان الشبكة (Network Security Architecture)
توزيع الخوادم واستراتيجية العزل (Segmentation).

```mermaid
graph LR
    subgraph "Internet"
        Client["📱 Guest Device / 💻 PC"]
    end

    subgraph "Public Network Intercept"
        FW1["🔥 Hardware Firewall"]
    end

    subgraph "DMZ (Isolated)"
        Nginx["🛡️ Nginx Gateway"]
        Redis["⚡ Redis (Session Store)"]
    end

    subgraph "Internal Private Network"
        FW2["🛡️ Internal ACLs / Firewall"]
        AppSrv["💻 Application Server (Flask)"]
        Monitor["📊 SOC / Prometheus"]
    end

    subgraph "DB Zone (Air-Gapped Logic)"
        DBSrv[("🗄️ Database Server")]
    end

    %% Connections
    Client --- FW1
    FW1 --- Nginx
    Nginx --- Redis
    Nginx --- FW2
    FW2 --- AppSrv
    AppSrv --- Monitor
    AppSrv --- DBSrv

    %% Legend/Style
    style FW1 fill:#ff5733,stroke:#c70039;
    style FW2 fill:#ff5733,stroke:#c70039;
    style DBSrv fill:#27ae60,stroke:#1d8348,color:#fff;
```

---

## 4. مصفوفة STRIDE والتحصين (Hardening)

| النوع | المخطر | استراتيجية التخفيف (Mitigation) |
| :--- | :--- | :--- |
| **Spoofing** | انتحال الهوية | استخدام **MFA** و **JWT** مع توقيع رقمي فريد لكل مستخدم. |
| **Tampering** | التلاعب بالبيانات | التحقق من صحة المدخلات **Input Validation** و **Checksums**. |
| **Repudiation** | الإنكار | نظام **Audit Log** كامل يسجل كل إجراء بالثانية وعنوان الـ IP. |
| **Information Disclosure** | تسريب البيانات | تشفير **AES-256** للبيانات الحساسة و **TLS 1.3** للمراسلات. |
| **Denial of Service** | حجب الخدمة | تطبيق **Rate Limiting** و **Request Timeout** و **WAF**. |
| **Elevation of Privilege** | رفع الصلاحيات | تطبيق مبدأ **Least Privilege** ونظام **RBAC** صارم. |
