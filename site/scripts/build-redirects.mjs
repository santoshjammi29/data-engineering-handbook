#!/usr/bin/env node
/**
 * Generates zero-server meta-refresh redirect stubs + _redirects + CNAME
 * so legacy moderndataengineer.uk bookmarks never 404 after collapsing 64 -> 5 pillars.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST_DIR = path.join(SITE_DIR, 'dist');

const REDIRECTS = [
  ['/guided-learning', '/learn/study-plans/'],
  ['/learning-paths', '/learn/study-plans/'],
  ['/stages', '/learn/study-plans/'],
  ['/curriculum-1200', '/learn/curriculum-1200/'],
  ['/plan', '/learn/study-plans/'],
  ['/databricks', '/learn/databricks/'],
  ['/fabric', '/learn/azure-fabric/'],
  ['/snowflake', '/learn/snowflake/'],
  ['/azure', '/learn/azure-fabric/'],
  ['/azure-sql', '/learn/sql/'],
  ['/sql', '/learn/sql/'],
  ['/python', '/learn/python-fullstack/'],
  ['/dbt', '/learn/dbt/'],
  ['/spark-engine', '/learn/pyspark/'],
  ['/spark-catalyst', '/learn/pyspark/'],
  ['/visualizer', '/learn/pyspark/'],
  ['/code-practice', '/practice/spark-experiments/'],
  ['/code-practice/databricks', '/practice/heavy-spark/'],
  ['/labs', '/practice/settlement-lab/'],
  ['/git-devops', '/practice/git-devops/'],
  ['/iac', '/practice/iac-starter/'],
  ['/system-design', '/architecture/system-design/'],
  ['/whiteboards', '/architecture/whiteboards/'],
  ['/blueprints', '/architecture/blueprints/'],
  ['/modern-stack', '/reference/platform-matrix/'],
  ['/streaming', '/architecture/streaming/'],
  ['/banking', '/architecture/banking-risk/'],
  ['/dataops', '/architecture/dataops/'],
  ['/security', '/architecture/security/'],
  ['/concepts', '/reference/core-terms/'],
  ['/mindmap', '/reference/core-terms/'],
  ['/cheat-sheet', '/reference/dataops-runbooks/'],
  ['/qa-prep', '/interviews/prep-hub/'],
  ['/interview', '/interviews/talking-points/'],
  ['/company-research', '/interviews/prep-hub/'],
  ['/boost', '/interviews/prep-hub/'],
  ['/studio', '/review/'],
  ['/goal', '/review/'],
  ['/deployments', '/review/'],
  ['/search-topics', '/'],
  ['/browser', '/'],
];

if (!fs.existsSync(DIST_DIR)) {
  console.error('[redirects] dist/ not found; run astro build first');
  process.exit(1);
}

const redirectLines = [];
for (const [from, to] of REDIRECTS) {
  const dir = path.join(DIST_DIR, from.replace(/^\//, ''));
  fs.mkdirSync(dir, { recursive: true });
  const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Redirecting to ${to}</title>
  <link rel="canonical" href="https://moderndataengineer.uk${to}" />
  <meta http-equiv="refresh" content="0; url=${to}" />
</head>
<body>
  <p>This page moved to <a href="${to}">${to}</a>.</p>
</body>
</html>
`;
  fs.writeFileSync(path.join(dir, 'index.html'), html, 'utf8');
  redirectLines.push(`${from} ${to} 301`);
  redirectLines.push(`${from}/ ${to} 301`);
}

fs.writeFileSync(path.join(DIST_DIR, '_redirects'), redirectLines.join('\n') + '\n', 'utf8');
if (process.env.WRITE_CNAME === '1') {
  fs.writeFileSync(path.join(DIST_DIR, 'CNAME'), 'moderndataengineer.uk\n', 'utf8');
  console.log(`[redirects] wrote ${REDIRECTS.length} legacy redirect stubs + _redirects + CNAME`);
} else {
  console.log(`[redirects] wrote ${REDIRECTS.length} legacy redirect stubs + _redirects (CNAME skipped; set WRITE_CNAME=1 for custom domain cutover)`);
}
