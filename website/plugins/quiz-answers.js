// Saves quiz answers to quizzes/<topic>.json while the site runs on `npm start`.
// This is for editing the pages; students use scripts/course_site.py, which saves the same way.
const fs = require('fs');
const path = require('path');

const TOPIC = /^[a-z0-9_]+$/;
const QUESTION = /^Q\d+$/;

function send(res, status, body) {
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json');
  res.end(JSON.stringify(body));
}

function readAnswers(file, topic) {
  if (!fs.existsSync(file)) return {topic, answers: {}};
  const data = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (!data || typeof data.answers !== 'object') throw new Error('no "answers" field');
  return data;
}

function writeAnswers(file, data) {
  const sorted = Object.keys(data.answers).sort((a, b) => a.localeCompare(b, 'en', {numeric: true}));
  const answers = Object.fromEntries(sorted.map((id) => [id, data.answers[id]]));
  fs.mkdirSync(path.dirname(file), {recursive: true});
  fs.writeFileSync(`${file}.tmp`, `${JSON.stringify({topic: data.topic, answers}, null, 2)}\n`);
  fs.renameSync(`${file}.tmp`, file);
}

// Blocks other websites open in the same browser from reading or changing answers.
function fromThisSite(req) {
  const {origin, host} = req.headers;
  if (req.headers['sec-fetch-site'] === 'cross-site') return false;
  return !origin || new URL(origin).host === host;
}

function handler(siteDir) {
  return (req, res) => {
    if (!fromThisSite(req)) return send(res, 403, {error: 'Request from another site'});

    const topic = new URL(req.url, 'http://localhost').searchParams.get('topic') ?? '';
    if (!TOPIC.test(topic)) return send(res, 400, {error: 'Invalid topic'});
    const file = path.join(siteDir, '..', 'quizzes', `${topic}.json`);

    const reply = (update) => {
      let data;
      try {
        data = readAnswers(file, topic);
      } catch (e) {
        // Never overwrite a file that cannot be read.
        return send(res, 500, {error: `quizzes/${topic}.json is not valid (${e.message}). Fix it, then reload.`});
      }
      if (update) {
        data.answers[update.id] = update.answer;
        writeAnswers(file, data);
      }
      return send(res, 200, data);
    };

    if (req.method === 'GET') return reply();
    if (req.method !== 'POST') return send(res, 405, {error: 'Method not allowed'});

    const chunks = [];
    req.on('data', (chunk) => chunks.push(chunk));
    req.on('end', () => {
      let update;
      try {
        update = JSON.parse(Buffer.concat(chunks).toString('utf8'));
      } catch {
        return send(res, 400, {error: 'Invalid request'});
      }
      if (!QUESTION.test(update?.id) || typeof update.answer !== 'string') {
        return send(res, 400, {error: 'Invalid answer'});
      }
      return reply(update);
    });
  };
}

module.exports = function quizAnswersPlugin({siteDir, baseUrl}) {
  return {
    name: 'quiz-answers',
    configureWebpack(config, isServer) {
      if (isServer || process.env.NODE_ENV !== 'development') return {};
      return {
        devServer: {
          // Docusaurus merges this with its own setupMiddlewares and concatenates the two results,
          // so we add to the shared list and return nothing more.
          setupMiddlewares: (middlewares) => {
            middlewares.unshift({name: 'quiz-answers', path: `${baseUrl}__quiz`, middleware: handler(siteDir)});
            return [];
          },
        },
      };
    },
  };
};
