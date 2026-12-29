#!/usr/bin/env node
/**
 * Build-time sync: pulls canonical handbook Markdown and whiteboards into
 * site/src/content/docs/ and site/public/whiteboards/ WITHOUT duplicating
 * content inside git.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const REPO_ROOT = path.resolve(SITE_DIR, '..');
const DOCS_OUT = path.join(SITE_DIR, 'src', 'content', 'docs');
const WB_OUT = path.join(SITE_DIR, 'public', 'whiteboards');

// Pillar mapping: keeps 64 old routes collapsed into 5 clear cognitive pillars
const PILLAR_FILES = [
  // 1 · Learn
  { src: 'docs/study-plans.md', dest: 'learn/study-plans.md', title: 'Study Plans & Progression' },
  { src: 'databricks/README.md', dest: 'learn/databricks/index.md', title: 'Databricks & Lakehouse' },
  { src: 'pyspark/README.md', dest: 'learn/pyspark/index.md', title: 'PySpark & Spark Internals' },
  { src: 'sql/README.md', dest: 'learn/sql/index.md', title: 'SQL & Analytics Engineering' },
  { src: 'sql/dbt/README.md', dest: 'learn/dbt/index.md', title: 'dbt & Analytics Engineering' },
  { src: 'sql/snowflake/README.md', dest: 'learn/snowflake/index.md', title: 'Snowflake Hub' },
  { src: 'databricks/azure-reference/README.md', dest: 'learn/azure-fabric/index.md', title: 'Azure, Fabric & DP-700' },
  { src: 'python-fullstack-engineering/README.md', dest: 'learn/python-fullstack/index.md', title: 'Python Full-Stack Data Engineering' },
  { src: 'curriculum-1200/README.md', dest: 'learn/curriculum-1200/index.md', title: 'DE 1200 Curriculum' },

  // 2 · Practice
  { src: 'pyspark/experiments/README.md', dest: 'practice/spark-experiments/index.md', title: 'Spark Experiments & Benchmarks' },
  { src: 'dataops-cicd/banking-core-infrastructure/coding/README.md', dest: 'practice/git-devops/index.md', title: 'Git & DevOps Scripting' },
  { src: 'dataops-cicd/exercises/terraform_lakehouse_starter/README.md', dest: 'practice/iac-starter/index.md', title: 'Terraform + Bicep Lakehouse Starter' },
  { src: 'databricks/projects/heavy-spark/README.md', dest: 'practice/heavy-spark/index.md', title: 'Heavy Spark Sizing Lab' },
  { src: 'databricks/projects/settlement-lab/README.md', dest: 'practice/settlement-lab/index.md', title: 'Settlement Reconciliation Lab' },

  // 3 · Architecture
  { src: 'data-system-design/README.md', dest: 'architecture/system-design/index.md', title: 'Data System Design' },
  { src: 'data-system-design/streaming/README.md', dest: 'architecture/streaming/index.md', title: 'Streaming & CDC' },
  { src: 'data-system-design/docs/obt_vs_star_schema_vs_data_vault.md', dest: 'architecture/data-modeling.md', title: 'OBT vs Star Schema vs Data Vault' },
  { src: 'production-chronicles/README.md', dest: 'architecture/production-chronicles/index.md', title: 'Production Chronicles' },
  { src: 'databricks/projects/blueprints/README.md', dest: 'architecture/blueprints/index.md', title: 'Lakehouse Blueprints' },
  { src: 'databricks/projects/banking-risk/README.md', dest: 'architecture/banking-risk/index.md', title: 'Banking Risk & ALM (BCBS 239)' },
  { src: 'dataops-cicd/README.md', dest: 'architecture/dataops/index.md', title: 'DataOps & CI/CD' },
  { src: 'dataops-cicd/security/README.md', dest: 'architecture/security/index.md', title: 'Cloud & Lakehouse Security' },
  { src: 'assets/whiteboards/README.md', dest: 'architecture/whiteboards/index.md', title: 'Whiteboard Gallery' },

  // 4 · Reference
  { src: 'docs/40_data_engineering_terms.md', dest: 'reference/core-terms.md', title: '40 Core Data Engineering Terms' },
  { src: 'docs/databricks_vs_snowflake_vs_fabric.md', dest: 'reference/platform-matrix.md', title: 'Databricks vs Snowflake vs Fabric' },
  { src: 'dataops-cicd/reference/runbooks/README.md', dest: 'reference/dataops-runbooks/index.md', title: 'DataOps Incident Runbooks' },
  { src: 'python-fullstack-engineering/runbooks/README.md', dest: 'reference/python-runbooks/index.md', title: 'Python Production Runbooks' },
  { src: 'sql/docs/clickhouse_olap_internals_and_duckdb_comparison.md', dest: 'reference/olap-internals.md', title: 'ClickHouse vs DuckDB & OLAP Internals' },

  // 5 · Interviews
  { src: 'INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md', dest: 'interviews/talking-points.md', title: '90 Master Talking Points' },
  { src: 'data-system-design/interview-preparation/README.md', dest: 'interviews/prep-hub/index.md', title: 'System Design Interview Hub' },
  { src: 'python-fullstack-engineering/interview/README.md', dest: 'interviews/python-interviews/index.md', title: 'Python Full-Stack Interviews' },
];

function ensureFrontmatter(raw, title) {
  const trimmed = raw.trimStart();
  if (trimmed.startsWith('---\n')) {
    return raw;
  }
  const safeTitle = title.replaceAll('"', '\\"');
  return `---\ntitle: "${safeTitle}"\n---\n\n${raw}`;
}

function rewriteAssetLinks(markdown, srcRelPath) {
  const srcDir = path.posix.dirname(srcRelPath.replaceAll('\\', '/'));
  let out = markdown
    .replaceAll('(assets/whiteboards/', '(/whiteboards/')
    .replaceAll('(../assets/whiteboards/', '(/whiteboards/')
    .replaceAll('(../../assets/whiteboards/', '(/whiteboards/')
    .replaceAll('(../../../assets/whiteboards/', '(/whiteboards/')
    .replaceAll('src="assets/whiteboards/', 'src="/whiteboards/');

  // Ensure any remaining relative image references resolve cleanly on the static hub
  // without breaking Astro's Vite image bundler (e.g. Interactive_cheat_sheet.png).
  out = out.replace(
    /!\[([^\]]*)\]\((?!https?:\/\/|\/|data:)([^)\s]+)\)/g,
    (match, alt, imgPath) => {
      if (imgPath.includes('whiteboards/')) return match;
      const resolved = path.posix.normalize(path.posix.join(srcDir, imgPath));
      if (fs.existsSync(path.join(REPO_ROOT, resolved))) {
        const destFile = path.join(SITE_DIR, 'public', 'handbook-assets', resolved);
        fs.mkdirSync(path.dirname(destFile), { recursive: true });
        fs.copyFileSync(path.join(REPO_ROOT, resolved), destFile);
        return `![${alt}](/handbook-assets/${resolved})`;
      }
      return `\`[${alt || path.posix.basename(imgPath)}]\``;
    },
  );
  return out;
}

function cleanGeneratedDirs() {
  for (const pillar of ['learn', 'practice', 'architecture', 'reference', 'interviews']) {
    fs.rmSync(path.join(DOCS_OUT, pillar), { recursive: true, force: true });
  }
  fs.rmSync(WB_OUT, { recursive: true, force: true });
  fs.rmSync(path.join(SITE_DIR, 'public', 'handbook-assets'), { recursive: true, force: true });
}

function syncWhiteboards() {
  const wbSrc = path.join(REPO_ROOT, 'assets', 'whiteboards');
  if (!fs.existsSync(wbSrc)) return 0;
  fs.mkdirSync(WB_OUT, { recursive: true });
  let count = 0;
  for (const entry of fs.readdirSync(wbSrc, { withFileTypes: true })) {
    if (entry.isFile() && entry.name.endsWith('.webp')) {
      fs.copyFileSync(path.join(wbSrc, entry.name), path.join(WB_OUT, entry.name));
      count += 1;
    }
  }
  return count;
}

function syncMarkdown() {
  let synced = 0;
  let skipped = 0;
  for (const item of PILLAR_FILES) {
    const absSrc = path.join(REPO_ROOT, item.src);
    if (!fs.existsSync(absSrc)) {
      console.warn(`[sync] missing source, skipping: ${item.src}`);
      skipped += 1;
      continue;
    }
    const raw = fs.readFileSync(absSrc, 'utf8');
    const transformed = ensureFrontmatter(rewriteAssetLinks(raw, item.src), item.title);
    const absDest = path.join(DOCS_OUT, item.dest);
    fs.mkdirSync(path.dirname(absDest), { recursive: true });
    fs.writeFileSync(absDest, transformed, 'utf8');
    synced += 1;
  }
  return { synced, skipped };
}

cleanGeneratedDirs();
const { synced, skipped } = syncMarkdown();
const wbCount = syncWhiteboards();
console.log(`[sync] synced ${synced} pages (${skipped} missing), ${wbCount} whiteboards -> site/`);
