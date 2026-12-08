# Cross-Cloud IaC Comparison: Azure ADLS Gen2 vs. AWS S3 vs. GCP Cloud Storage

> **Track**: `Cross-Platform Secondary Track` (preserves legacy `aws_s3_bucket` HCL from earlier Module 02 while anchoring AzureRM as the repository's primary enterprise track).

---

## 1. Provider, State Locking & Keyless Auth Comparison

| Capability | Microsoft Azure (`azurerm`) | Amazon Web Services (`aws`) | Google Cloud Platform (`google`) |
|---|---|---|---|
| **Remote State Backend** | `backend "azurerm"` (Azure Blob Storage) | `backend "s3"` | `backend "gcs"` |
| **Native State Locking** | **Built-in Blob Lease** (`AcquireLease` API) | S3 native lockfile (`use_lockfile = true` in TF 1.10+) or DynamoDB table | **Built-in GCS Object Generation Locking** |
| **Keyless CI/CD Auth** | **Microsoft Entra Workload Identity Federation** (`use_oidc = true`) | **AWS IAM OIDC Identity Provider** (`sts:AssumeRoleWithWebIdentity`) | **GCP Workload Identity Federation** (Pool + Service Account impersonation) |
| **Lakehouse Object Store** | `azurerm_storage_account` (`is_hns_enabled = true` for ADLS Gen2) | `aws_s3_bucket` + `aws_s3_bucket_server_side_encryption_configuration` | `google_storage_bucket` (Uniform Bucket-Level Access) |

---

## 2. Preserved AWS S3 Reference Configuration

The following HCL block is preserved verbatim from the repository's original Module 02 AWS example for multi-cloud teams:

```hcl
# [Cross-Cloud Reference] Production Lakehouse Storage & IAM Declarative Definition (AWS)
terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

resource "aws_s3_bucket" "lakehouse_storage" {
  bucket        = "enterprise-lakehouse-production-storage"
  force_destroy = false

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "lakehouse_encryption" {
  bucket = aws_s3_bucket.lakehouse_storage.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms"
    }
  }
}
```

---

## 3. Equivalent Google Cloud Storage (GCP) Reference

For GCP BigLake / Dataproc lakehouse buckets, the equivalent declarative pattern uses `uniform_bucket_level_access` and CMEK KMS encryption:

```hcl
# [Cross-Cloud Reference] GCP Cloud Storage Lakehouse Bucket
resource "google_storage_bucket" "lakehouse_storage" {
  name                        = "enterprise-lakehouse-production-storage"
  location                    = "US"
  force_destroy               = false
  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  encryption {
    default_kms_key_name = "<GCP_KMS_KEY_RESOURCE_ID>"
  }

  lifecycle {
    prevent_destroy = true
  }
}
```

---

## 4. Key Azure vs. AWS / GCP Architectural Differences

1. **Hierarchical Namespace (`is_hns_enabled = true`)**: AWS S3 and GCS are flat object stores (directory renames are `O(N)` copy+delete), whereas ADLS Gen2 provides true atomic `O(1)` directory renames and POSIX ACLs needed by Azure Databricks and Synapse Spark workloads.
2. **Encryption by Default**: Azure Storage encrypts all data at rest with AES-256 by default (and supports CMK via `azurerm_storage_account_customer_managed_key` + Key Vault), whereas older S3 configurations required explicit `aws_s3_bucket_server_side_encryption_configuration` blocks to enforce `aws:kms`.
3. **Destruction Guards**: All three providers support `lifecycle { prevent_destroy = true }` in Terraform alongside cloud-native safeguards (`force_destroy = false` in AWS/GCP; `prevent_deletion_if_contains_resources = true` and storage immutability/resource locks in Azure).
