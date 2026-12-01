import { useEffect, useMemo, useRef, useState } from 'react';
import Dither from './components/Dither.jsx';

const starterPrompts = [
  { title: 'Show my apps', detail: 'Browse Start Menu apps', prompt: 'Show me the apps I can open.' },
  { title: 'Check my system', detail: 'See memory and storage', prompt: 'Give me a quick summary of my system information.' },
  { title: 'Switch windows', detail: 'Bring an open window forward', prompt: 'Show my open windows.' },
  { title: 'Ask about my screen', detail: 'Gemini will ask before seeing it', prompt: 'Describe what is on my screen and answer my question about it.' },
  { title: 'Search the web', detail: 'Find current information with sources', prompt: 'Search the web for current information and cite your sources.' },
  { title: 'Browse my Downloads', detail: 'List files in my Downloads folder', prompt: 'List the files in my Downloads folder.' },
];

function Icon({ name, size = 18 }) {
  const common = { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.7, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true };
  const paths = {
    spark: <><path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-2-5.8L4 11l6-2.2L12 3Z"/><path d="m19 15 .8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8L19 15Z"/></>,
    chat: <><path d="M20 11.5a7.5 7.5 0 0 1-8 7.5 8.8 8.8 0 0 1-3.4-.7L4 20l1.3-3.8A7 7 0 0 1 4 12c0-4.1 3.6-7 8-7s8 2.4 8 6.5Z"/><path d="M8 12h.01M12 12h.01M16 12h.01"/></>,
    grid: <><rect x="4" y="4" width="6" height="6" rx="1.5"/><rect x="14" y="4" width="6" height="6" rx="1.5"/><rect x="4" y="14" width="6" height="6" rx="1.5"/><rect x="14" y="14" width="6" height="6" rx="1.5"/></>,
    settings: <><circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1 1.2.9-1.2 2.1-1.4-.6a7.5 7.5 0 0 1-1.4.8l-.2 1.5h-2.4l-.2-1.5a7.5 7.5 0 0 1-1.5-.8l-1.3.6-1.2-2.1 1.2-.9a6.8 6.8 0 0 1 0-1.7l-1.2-.9 1.2-2.1 1.4.6a7.5 7.5 0 0 1 1.4-.8l.2-1.5h2.4l.2 1.5a7.5 7.5 0 0 1 1.5.8l1.3-.6 1.2 2.1-1.2.9a6.8 6.8 0 0 1 0 1.7Z" transform="translate(-2 -2) scale(1.15)"/></>,
    plus: <><path d="M12 5v14M5 12h14"/></>,
    send: <><path d="m21 3-7.5 18-3.8-7.7L2 9.5 21 3Z"/><path d="M9.7 13.3 21 3"/></>,
    stop: <rect x="7" y="7" width="10" height="10" rx="2" fill="currentColor" stroke="none" />,
    apps: <><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M8 8h.01M12 8h.01M16 8h.01M7 13h10M7 16h6"/></>,
    windows: <><rect x="3" y="4" width="13" height="12" rx="2"/><path d="M8 20h12a1 1 0 0 0 1-1V8M7 20v-4"/></>,
    clipboard: <><rect x="5" y="5" width="14" height="16" rx="2"/><path d="M9 5V3h6v2M9 10h6M9 14h6M9 18h3"/></>,
    chevron: <path d="m9 18 6-6-6-6"/>,
    down: <path d="M12 5v14M6 13l6 6 6-6"/>,
    close: <><path d="m18 6-12 12M6 6l12 12"/></>,
    copy: <><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a1 1 0 0 1 1-1h9"/></>,
    speaker: <><path d="M11 5 6 9H3v6h3l5 4V5Z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/></>,
    microphone: <><rect x="9" y="2.5" width="6" height="12" rx="3"/><path d="M5 11.5a7 7 0 0 0 14 0M12 18.5V22M9 22h6"/></>,
    check: <path d="m4 12 5 5L20 6"/>,
    shield: <><path d="M12 3 19 6v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6l7-3Z"/><path d="m9 12 2 2 4-4"/></>,
    alert: <><path d="M12 4 3 20h18L12 4Z"/><path d="M12 10v4M12 17h.01"/></>,
    sun: <><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.4 4.4l1.4 1.4M18.2 18.2l1.4 1.4M2.5 12h2M19.5 12h2M4.4 19.6l1.4-1.4M18.2 5.8l1.4-1.4"/></>,
    moon: <path d="M20 14.4A8.4 8.4 0 0 1 9.6 4 8.4 8.4 0 1 0 20 14.4Z"/>,
    panel: <><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M9.5 4.5v15"/></>,
  };
  return <svg {...common}>{paths[name] || paths.spark}</svg>;
}

function splitNotes(text) {
  const source = String(text || '');
  const at = source.indexOf('[Error]');
  if (at === 0) return { body: '', error: source.slice(7).trim() };
  if (at > 0 && source.slice(at - 2, at) === '\n\n') {
    return { body: source.slice(0, at - 2), error: source.slice(at + 7).trim() };
  }
  return { body: source, error: '' };
}

function parseBlocks(source) {
  const blocks = [];
  const lines = String(source || '').replace(/\r\n/g, '\n').split('\n');
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) { i += 1; continue; }

    if (/^\s*```/.test(line)) {
      const lang = line.replace(/^\s*```/, '').trim();
      const code = [];
      i += 1;
      while (i < lines.length && !/^\s*```\s*$/.test(lines[i])) { code.push(lines[i]); i += 1; }
      i += 1;
      blocks.push({ kind: 'code', lang, code: code.join('\n') });
      continue;
    }

    const heading = line.match(/^\s{0,3}(#{1,6})\s+(.*)$/);
    if (heading) {
      blocks.push({ kind: 'heading', level: heading[1].length, text: heading[2] });
      i += 1;
      continue;
    }

    if (/^\s{0,3}(-{3,}|\*{3,}|_{3,})\s*$/.test(line)) {
      blocks.push({ kind: 'rule' });
      i += 1;
      continue;
    }

    const orderedMatch = line.match(/^\s*(\d+)[.)]\s+(.*)$/);
    const bulletMatch = orderedMatch ? null : line.match(/^\s*([-*+])\s+(.*)$/);
    if (orderedMatch || bulletMatch) {
      const ordered = Boolean(orderedMatch);
      const itemPattern = ordered ? /^\s*(\d+)[.)]\s+(.*)$/ : /^\s*([-*+])\s+(.*)$/;
      const items = [];
      while (i < lines.length) {
        const item = lines[i].match(itemPattern);
        if (item) { items.push(item[2]); i += 1; continue; }
        if (!lines[i].trim()) break;
        if (items.length && /^\s{2,}\S/.test(lines[i])) { items[items.length - 1] += ` ${lines[i].trim()}`; i += 1; continue; }
        break;
      }
      blocks.push({ kind: 'list', ordered, items });
      continue;
    }

    if (/^\s{0,3}>\s?/.test(line)) {
      const quote = [];
      while (i < lines.length && /^\s{0,3}>\s?/.test(lines[i])) { quote.push(lines[i].replace(/^\s{0,3}>\s?/, '')); i += 1; }
      blocks.push({ kind: 'quote', text: quote.join('\n') });
      continue;
    }

    const paragraph = [line];
    i += 1;
    while (
      i < lines.length
      && lines[i].trim()
      && !/^\s*```/.test(lines[i])
      && !/^\s{0,3}#{1,6}\s/.test(lines[i])
      && !/^\s*([-*+]|\d+[.)])\s+/.test(lines[i])
      && !/^\s{0,3}>\s?/.test(lines[i])
    ) {
      paragraph.push(lines[i]);
      i += 1;
    }
    blocks.push({ kind: 'paragraph', text: paragraph.join('\n') });
  }
  return blocks;
}

const INLINE_PATTERN = /(`[^`\n]+`)|(\*\*[^*\n]+\*\*)|(__[^_\n]+__)|(\*[^*\n]+\*)|(\[[^\]\n]+\]\(https?:\/\/[^\s)]+\))|(https?:\/\/[^\s<>"']+)/g;

function openLink(event, href, bridge) {
  event.preventDefault();
  if (bridge) bridge.openExternalUrl(href);
  else window.open(href, '_blank', 'noopener');
}

function Inline({ text, bridge }) {
  const source = String(text || '');
  const nodes = [];
  let last = 0;
  let match;
  INLINE_PATTERN.lastIndex = 0;
  while ((match = INLINE_PATTERN.exec(source)) !== null) {
    if (match.index > last) nodes.push(source.slice(last, match.index));
    const token = match[0];
    const key = `${match.index}-${token.slice(0, 16)}`;
    if (token.startsWith('`')) {
      nodes.push(<code key={key} className="inline-code">{token.slice(1, -1)}</code>);
    } else if (token.startsWith('**') || token.startsWith('__')) {
      nodes.push(<strong key={key}>{token.slice(2, -2)}</strong>);
    } else if (token.startsWith('*') && token.endsWith('*')) {
      nodes.push(<em key={key}>{token.slice(1, -1)}</em>);
    } else if (token.startsWith('[')) {
      const split = token.indexOf('](');
      const label = token.slice(1, split);
      const href = token.slice(split + 2, -1);
      nodes.push(<a key={key} href={href} onClick={(event) => openLink(event, href, bridge)}>{label}</a>);
    } else {
      const href = token.replace(/[.,;:!?]+$/, '');
      nodes.push(<a key={key} href={href} onClick={(event) => openLink(event, href, bridge)}>{href}</a>);
    }
    last = INLINE_PATTERN.lastIndex;
  }
  if (last < source.length) nodes.push(source.slice(last));
  return <>{nodes}</>;
}

async function copyToClipboard(text, bridge) {
  try {
    if (bridge?.copyText) { bridge.copyText(text); return true; }
  } catch {
    /* fall through to the browser clipboard */
  }
  try {
    await navigator.clipboard?.writeText(text);
    return true;
  } catch {
    return false;
  }
}

function CodeBlock({ code, lang, bridge }) {
  const [copied, setCopied] = useState(false);
  const timer = useRef(0);
  useEffect(() => () => window.clearTimeout(timer.current), []);
  const copy = async () => {
    if (!(await copyToClipboard(code, bridge))) return;
    setCopied(true);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setCopied(false), 1600);
  };
  return (
    <div className="code-block">
      <div className="code-head">
        <span>{lang || 'text'}</span>
        <button onClick={copy} className={copied ? 'is-copied' : ''}>
          <Icon name={copied ? 'check' : 'copy'} size={13} />
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>
      <pre><code>{code}</code></pre>
    </div>
  );
}

function Markdown({ text, bridge }) {
  const { body, error } = useMemo(() => splitNotes(text), [text]);
  const blocks = useMemo(() => parseBlocks(body), [body]);
  return (
    <div className="message-text">
      {blocks.map((block, index) => {
        const key = `${block.kind}-${index}`;
        if (block.kind === 'code') return <CodeBlock key={key} code={block.code} lang={block.lang} bridge={bridge} />;
        if (block.kind === 'heading') {
          const Tag = `h${Math.min(block.level + 1, 5)}`;
          return <Tag key={key} className="md-heading"><Inline text={block.text} bridge={bridge} /></Tag>;
        }
        if (block.kind === 'rule') return <hr key={key} className="md-rule" />;
        if (block.kind === 'list') {
          const Tag = block.ordered ? 'ol' : 'ul';
          return (
            <Tag key={key} className="md-list">
              {block.items.map((item, itemIndex) => <li key={itemIndex}><Inline text={item} bridge={bridge} /></li>)}
            </Tag>
          );
        }
        if (block.kind === 'quote') return <blockquote key={key} className="md-quote"><Inline text={block.text} bridge={bridge} /></blockquote>;
        return <p key={key} className="md-para"><Inline text={block.text} bridge={bridge} /></p>;
      })}
      {error && (
        <div className="message-error" role="alert">
          <Icon name="alert" size={15} />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
}

function App() {
  const [bridge, setBridge] = useState(null);
  const [bridgeError, setBridgeError] = useState('');
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState('');
  const [model, setModel] = useState('Gemini');
  const [clipboardOn, setClipboardOn] = useState(false);
  const [voiceBusy, setVoiceBusy] = useState(false);
  const [welcomeHint, setWelcomeHint] = useState('');
  const [working, setWorking] = useState(false);
  const [toolStatus, setToolStatus] = useState('');
  const [panel, setPanel] = useState('chat');
  const [following, setFollowing] = useState(true);
  const [copiedIndex, setCopiedIndex] = useState(-1);
  const endRef = useRef(null);
  const inputRef = useRef(null);
  const conversationRef = useRef(null);
  const copyTimer = useRef(0);
  const toastTimer = useRef(0);
  const stepsRef = useRef([]);
  const [theme, setTheme] = useState(() => {
    try { return localStorage.getItem('spark.theme') === 'light' ? 'light' : 'dark'; } catch { return 'dark'; }
  });
  const [collapsed, setCollapsed] = useState(() => {
    try { return localStorage.getItem('spark.sidebar') === 'collapsed'; } catch { return false; }
  });
  const [steps, setSteps] = useState([]);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    if (!window.qt?.webChannelTransport || !window.QWebChannel) {
      setBridgeError('SPARK could not connect the desktop controls. Close and reopen the app.');
      return undefined;
    }
    let active = true;
    const timeout = window.setTimeout(() => {
      if (active) setBridgeError('SPARK is taking too long to connect to desktop controls.');
    }, 5000);
    try {
      new window.QWebChannel(window.qt.webChannelTransport, (channel) => {
        if (!active) return;
        window.clearTimeout(timeout);
        const api = channel.objects.spark;
        if (!api || typeof api.event?.connect !== 'function') {
          setBridgeError('SPARK could not connect the desktop controls. Close and reopen the app.');
          return;
        }
        try {
          api.event.connect((raw) => {
            const event = JSON.parse(raw);
            if (event.type === 'history') setMessages(event.messages || []);
            if (event.type === 'message') setMessages((items) => [...items, event.message]);
            if (event.type === 'updateLast') setMessages((items) => items.map((item, i) => i === items.length - 1 ? { ...item, text: event.text } : item));
            if (event.type === 'clear') setMessages([]);
            if (event.type === 'voiceStatus') setVoiceBusy(Boolean(event.busy));
            if (event.type === 'voiceDraft') {
              setText(event.text || '');
              inputRef.current?.focus();
            }
            if (event.type === 'working') {
              const busy = Boolean(event.value);
              setWorking(busy);
              if (!busy) setToolStatus('');
              if (!busy && stepsRef.current.length) {
                const finished = stepsRef.current;
                setMessages((items) => items.map((item, index) => (
                  index === items.length - 1 && item.role === 'assistant' ? { ...item, steps: finished } : item
                )));
                stepsRef.current = [];
                setSteps([]);
              }
            }
            if (event.type === 'toolStatus') {
              const next = event.text || '';
              setToolStatus(next);
              if (next && stepsRef.current[stepsRef.current.length - 1] !== next) {
                stepsRef.current = [...stepsRef.current, next];
                setSteps(stepsRef.current);
              }
            }
            if (event.type === 'status') {
              setModel(event.model || 'Gemini');
              setClipboardOn(Boolean(event.clipboardEnabled));
              setWelcomeHint(event.welcomeHint || '');
            }
          });
          setBridge(api);
          setBridgeError('');
          api.ready();
        } catch {
          setBridge(null);
          setBridgeError('SPARK could not start its desktop connection. Close and reopen the app.');
        }
      });
    } catch {
      window.clearTimeout(timeout);
      setBridgeError('SPARK could not start its desktop connection. Close and reopen the app.');
    }
    return () => {
      active = false;
      window.clearTimeout(timeout);
    };
  }, []);

  useEffect(() => () => {
    window.clearTimeout(copyTimer.current);
    window.clearTimeout(toastTimer.current);
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem('spark.theme', theme); } catch { /* private mode */ }
  }, [theme]);

  useEffect(() => {
    try { localStorage.setItem('spark.sidebar', collapsed ? 'collapsed' : 'expanded'); } catch { /* private mode */ }
  }, [collapsed]);

  const notify = (message) => {
    setToast({ text: message, id: Date.now() });
    window.clearTimeout(toastTimer.current);
    toastTimer.current = window.setTimeout(() => setToast(null), 2400);
  };

  useEffect(() => {
    if (!following) return;
    endRef.current?.scrollIntoView({ behavior: working ? 'auto' : 'smooth', block: 'end' });
  }, [messages, toolStatus, working, following]);

  const scrollToLatest = () => {
    setFollowing(true);
    endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  };

  const handleConversationScroll = () => {
    const element = conversationRef.current;
    if (!element) return;
    const distance = element.scrollHeight - element.scrollTop - element.clientHeight;
    setFollowing(distance < 64);
  };

  useEffect(() => {
    const handleShortcut = (event) => {
      const modifier = event.ctrlKey || event.metaKey;
      const key = event.key.toLowerCase();
      if (modifier && key === 'k') {
        event.preventDefault();
        bridge?.clearChat();
        setPanel('chat');
        inputRef.current?.focus();
      } else if (modifier && key === ',') {
        event.preventDefault();
        bridge?.openSettings();
      } else if (modifier && event.shiftKey && key === 'l') {
        event.preventDefault();
        setTheme((current) => (current === 'dark' ? 'light' : 'dark'));
      } else if (modifier && key === 'b') {
        event.preventDefault();
        setCollapsed((current) => !current);
      } else if (modifier && key === 'l') {
        event.preventDefault();
        setPanel('chat');
        window.setTimeout(() => inputRef.current?.focus(), 0);
      } else if (event.key === 'Escape' && working) {
        event.preventDefault();
        bridge?.stopMessage();
      }
    };
    window.addEventListener('keydown', handleShortcut);
    return () => window.removeEventListener('keydown', handleShortcut);
  }, [bridge, working]);

  const resetComposerHeight = () => {
    if (inputRef.current) inputRef.current.style.height = 'auto';
  };

  const submit = (value = text) => {
    const prompt = value.trim();
    if (!prompt || !bridge || working) return;
    setText('');
    resetComposerHeight();
    stepsRef.current = [];
    setSteps([]);
    bridge.sendMessage(prompt);
    setFollowing(true);
    inputRef.current?.focus();
  };

  const stop = () => {
    bridge?.stopMessage();
    notify('Stopped. SPARK keeps the answer written so far.');
    inputRef.current?.focus();
  };

  const toggleClipboard = () => {
    const next = !clipboardOn;
    setClipboardOn(next);
    bridge?.toggleClipboard(next);
    notify(next ? 'Clipboard history is on. It clears when you turn it off.' : 'Clipboard history is off. Temporary history cleared.');
  };

  const toggleTheme = () => setTheme((current) => (current === 'dark' ? 'light' : 'dark'));

  const copyMessage = async (value, index) => {
    if (!(await copyToClipboard(value, bridge))) return;
    setCopiedIndex(index);
    window.clearTimeout(copyTimer.current);
    copyTimer.current = window.setTimeout(() => setCopiedIndex(-1), 1600);
  };

  const showWelcome = messages.length === 0;
  const lastIndex = messages.length - 1;
  const connecting = !bridge && !bridgeError;

  return (
    <div className={`app-shell ${collapsed ? 'is-collapsed' : ''}`}>
      <aside className="sidebar" aria-label="Sidebar">
        <div className="brand-row">
          <div className="brand-mark"><Icon name="spark" size={20} /></div>
          <div className="brand-name">spark<span className="brand-period">.</span><small>DESKTOP ASSISTANT</small></div>
          <button
            className="icon-button sidebar-collapse"
            title={collapsed ? 'Expand sidebar (Ctrl+B)' : 'Collapse sidebar (Ctrl+B)'}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            aria-expanded={!collapsed}
            onClick={() => setCollapsed((current) => !current)}
          ><Icon name="panel" /></button>
        </div>
        <button className="new-chat" title="New conversation (Ctrl+K)" onClick={() => bridge?.clearChat()}><Icon name="plus" size={17} /> <span>New conversation</span><kbd>Ctrl K</kbd></button>
        <div className="nav-label">WORKSPACE</div>
        <nav className="side-nav" aria-label="Main navigation">
          <button className={`nav-item ${panel === 'chat' ? 'active' : ''}`} title="Conversation" onClick={() => setPanel('chat')}><Icon name="chat" /><span>Conversation</span></button>
          <button className={`nav-item ${panel === 'tools' ? 'active' : ''}`} title="Desktop tools" onClick={() => setPanel('tools')}><Icon name="grid" /><span>Desktop tools</span><span className="nav-count">7</span></button>
        </nav>
        <div className="sidebar-spacer" />
        <div className="sidebar-tip"><div className="tip-icon"><Icon name="shield" size={16} /></div><div><strong>You stay in control</strong><p>Screen sharing and risky actions ask first.</p></div></div>
        <div className="shortcut-hints"><span><kbd>Ctrl</kbd><kbd>,</kbd> Settings</span><span><kbd>Esc</kbd> Stop reply</span><span><kbd>Ctrl</kbd><kbd>B</kbd> Sidebar</span></div>
        <button className="nav-item settings-link" title="Settings (Ctrl+,)" onClick={() => bridge?.openSettings()}><Icon name="settings" /><span>Settings</span></button>
        <div className="sidebar-version">SPARK <span>·</span> desktop</div>
      </aside>

      <main className="main-area">
        {bridgeError && <div className="bridge-error" role="alert">{bridgeError}</div>}
        <header className="topbar">
          <div className="breadcrumb"><span>Workspace</span><Icon name="chevron" size={14} /><strong>{panel === 'chat' ? 'Conversation' : 'Desktop tools'}</strong></div>
          <div className="topbar-actions">
            <span className={`model-pill ${working ? 'is-busy' : ''}`}><span className="model-dot" />{model}</span>
            <button
              className="icon-button theme-toggle"
              title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme (Ctrl+Shift+L)`}
              aria-label="Switch colour theme"
              onClick={toggleTheme}
            ><Icon name={theme === 'dark' ? 'sun' : 'moon'} /></button>
            <button className="icon-button" title="Settings (Ctrl+,)" onClick={() => bridge?.openSettings()}><Icon name="settings" /></button>
          </div>
        </header>

        {panel === 'tools' ? (
          <section className="tools-page">
            <div className="page-eyebrow">YOUR DESKTOP, WITH GUARDRAILS</div>
            <h1>Desktop tools</h1>
            <p className="page-lead">Ask SPARK in a conversation. Screen sharing and higher-impact actions ask first; simple tasks stay within the folders and shortcuts you name.</p>
            <div className="tools-grid">
              <ToolCard icon="apps" title="Apps" description="Browse Start Menu apps and open one by name." action="Show apps" onClick={() => { setPanel('chat'); bridge?.showApps(); }} />
              <ToolCard icon="windows" title="Open windows" description="See visible windows and bring one to the front." action="Show windows" onClick={() => { setPanel('chat'); bridge?.showWindows(); }} />
              <ToolCard icon="clipboard" title="Clipboard history" description="Optional, temporary text history stored in memory." action={clipboardOn ? 'Turn off history' : 'Turn on history'} onClick={toggleClipboard} badge={clipboardOn ? 'ON' : 'OFF'} />
              <ToolCard icon="shield" title="System details" description="Read basic memory, operating system, and storage information." action="Ask in chat" onClick={() => { setPanel('chat'); submit('Give me a quick summary of my system information.'); }} />
              <ToolCard icon="spark" title="Screen understanding" description="Ask Gemini about your primary display. SPARK requests approval before capture and upload." action="Ask about my screen" onClick={() => { setPanel('chat'); submit('Describe what is on my screen and answer my question about it.'); }} />
              <ToolCard icon="apps" title="Local files" description="Browse folders you name. Text you ask SPARK to read is sent to Gemini; edits create a backup." action="Browse Downloads" onClick={() => { setPanel('chat'); submit('List the files in my Downloads folder.'); }} />
              <ToolCard icon="spark" title="Saved memories" description="Review facts you explicitly asked SPARK to remember. Nothing is recalled automatically." action="Review memories" onClick={() => { setPanel('chat'); submit('Show me the memories I have explicitly asked SPARK to save.'); }} />
              <ToolCard icon="apps" title="Saved routines" description="Review named routines and ask SPARK to run one. Each system action still asks for approval." action="Review routines" onClick={() => { setPanel('chat'); submit('Show me the routines I have explicitly asked SPARK to save.'); }} />
              <ToolCard icon="windows" title="Web search" description="Search when you explicitly ask and show source links. Google API usage may be billable." action="Search the web" onClick={() => { setPanel('chat'); submit('Search the web for current information and cite your sources.'); }} />
              <ToolCard icon="chat" title="Browser page" description="Ask SPARK to read accessible text from a visible browser page. It asks before reading or following a link." action="Summarize current page" onClick={() => { setPanel('chat'); submit('Read and summarize the current page in my browser. If you need its window title, list my visible windows first.'); }} />
            </div>
            <div className="privacy-note"><Icon name="shield" size={17} /><span>Clipboard history is {clipboardOn ? 'on' : 'off'} and clears when switched off. Reading it with Gemini requires approval. Browser page text is sent to Gemini only after approval. Memories are saved only when you ask and are not added to replies automatically.</span></div>
          </section>
        ) : (
          <>
            <section
              className={`conversation ${showWelcome ? 'welcome-state' : ''}`}
              aria-label="Conversation"
              ref={conversationRef}
              onScroll={handleConversationScroll}
            >
              {showWelcome ? (
                <div className="welcome-wrap">
                  <div className="welcome-art"><Dither waveColor={[0.12, 0.56, 0.45]} backgroundColor="transparent" colorNum={4} pixelSize={4} disableAnimation enableMouseInteraction={false} intro={false} clickRipple={false} /><div className="art-fade" /></div>
                  <div className="welcome-copy">
                    <div className="welcome-kicker"><span className="kicker-line" /> YOUR DESKTOP, IN YOUR WORDS</div>
                    <h1>What can I help<br />you <em>get done?</em></h1>
                    <p>Ask a question or tell me what you need. I’ll check with you before taking action.</p>
                  </div>
                  {welcomeHint && <div className="welcome-hint"><span className="hint-indicator" /><span>{welcomeHint}</span><button onClick={() => bridge?.openSettings()}>Open settings</button></div>}
                  <div className="prompt-grid">
                    {starterPrompts.map((item, index) => (
                      <button className="prompt-card" key={item.title} style={{ animationDelay: `${index * 40}ms` }} onClick={() => submit(item.prompt)}>
                        <span>{item.title}</span><small>{item.detail}</small><span className="prompt-arrow"><Icon name="chevron" size={15} /></span>
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="message-list">
                  {messages.map((message, index) => {
                    const fromUser = message.role === 'user';
                    const streaming = !fromUser && working && index === lastIndex;
                    if (!fromUser && !message.text && streaming) return null;
                    return (
                      <article className={`message ${fromUser ? 'from-user' : 'from-spark'} ${streaming ? 'is-streaming' : ''}`} key={`${index}-${message.role}`}>
                        {!fromUser && <div className="assistant-mark"><Icon name="spark" size={15} /></div>}
                        <div className="message-content">
                          <div className="message-author">{fromUser ? 'You' : 'SPARK'}</div>
                          <Markdown text={message.text} bridge={bridge} />
                          {!fromUser && message.steps?.length > 0 && (
                            <details className="reply-steps">
                              <summary><Icon name="chevron" size={12} /><span>{message.steps.length} step{message.steps.length === 1 ? '' : 's'} completed</span></summary>
                              <ul>
                                {message.steps.map((step, stepIndex) => <li key={stepIndex}>{step}</li>)}
                              </ul>
                            </details>
                          )}
                          {!fromUser && !streaming && message.text.trim() && (
                            <div className="message-actions">
                              <button className="message-action" onClick={() => copyMessage(message.text, index)} aria-label="Copy reply">
                                <Icon name={copiedIndex === index ? 'check' : 'copy'} size={13} />
                                {copiedIndex === index ? 'Copied' : 'Copy'}
                              </button>
                              <button className="message-action" onClick={() => bridge?.speakText(message.text)} aria-label="Read reply aloud">
                                <Icon name="speaker" size={13} /> Read aloud
                              </button>
                              <button className="message-action" onClick={() => bridge?.stopSpeech()} aria-label="Stop speech">
                                <Icon name="stop" size={13} /> Stop
                              </button>
                            </div>
                          )}
                        </div>
                      </article>
                    );
                  })}
                  {working && (
                    <div className="typing-row" aria-live="polite">
                      <span className="assistant-mark"><Icon name="spark" size={15} /></span>
                      <span className="typing-dots"><i /><i /><i /></span>
                      <span className="tool-activity">{toolStatus || 'Thinking…'}</span>
                      {steps.length > 1 && <span className="step-count">{steps.length} steps</span>}
                    </div>
                  )}
                  <div ref={endRef} />
                </div>
              )}
            </section>

            <footer className="composer-area">
              {!following && !showWelcome && (
                <button className="jump-latest" onClick={scrollToLatest}><Icon name="down" size={14} /> Jump to latest</button>
              )}
              {!showWelcome && <div className="composer-context"><span className={`context-dot ${working ? 'busy' : ''}`} />{working ? 'SPARK is working' : 'Ready when you are'}{toolStatus && !working ? <span className="context-detail">{toolStatus}</span> : null}</div>}
              <div className={`composer ${working ? 'is-working' : ''}`}>
                <textarea
                  ref={inputRef}
                  value={text}
                  placeholder={connecting ? 'Connecting to SPARK…' : 'Message SPARK…'}
                  rows={1}
                  disabled={connecting}
                  onChange={(event) => {
                    setText(event.target.value);
                    event.target.style.height = 'auto';
                    event.target.style.height = `${Math.min(event.target.scrollHeight, 150)}px`;
                  }}
                  onKeyDown={(event) => {
                    if (event.key === 'Enter' && !event.shiftKey) {
                      event.preventDefault();
                      submit();
                    } else if (event.key === 'Escape' && !working) {
                      event.currentTarget.blur();
                    }
                  }}
                  aria-label="Message SPARK"
                />
                <div className="composer-bottom">
                  <div className="composer-tools">
                    <button className={`composer-tool ${clipboardOn ? 'selected' : ''}`} onClick={toggleClipboard} title="Toggle temporary clipboard history"><Icon name="clipboard" size={15} /><span>Clipboard {clipboardOn ? 'on' : 'off'}</span></button>
                    <button className="composer-tool" onClick={() => bridge?.showApps()} title="Show Start Menu apps"><Icon name="apps" size={15} /><span>Apps</span></button>
                    <button className="composer-tool" onClick={() => bridge?.recordVoice()} disabled={!bridge || working || voiceBusy} title="Record a short voice message"><Icon name="microphone" size={15} /><span>{voiceBusy ? 'Transcribing…' : 'Voice'}</span></button>
                  </div>
                  <div className="send-cluster">
                    <span className="enter-hint">{working ? 'Esc to stop' : 'Shift + Enter for a new line'}</span>
                    {working ? (
                      <button className="stop-button" onClick={stop} aria-label="Stop generating"><Icon name="stop" size={13} /><span>Stop</span></button>
                    ) : (
                      <button className="send-button" disabled={!text.trim() || !bridge} onClick={() => submit()} aria-label="Send message"><Icon name="send" size={17} /></button>
                    )}
                  </div>
                </div>
              </div>
              <div className="composer-disclaimer"><Icon name="shield" size={13} /><span>Screen sharing and higher-impact actions ask first</span></div>
            </footer>
          </>
        )}
        {toast && <div className="toast" role="status" key={toast.id}><Icon name="check" size={14} />{toast.text}</div>}
      </main>
    </div>
  );
}

function ToolCard({ icon, title, description, action, onClick, badge }) {
  return <article className="tool-card"><div className="tool-card-top"><div className="tool-card-icon"><Icon name={icon} size={19} /></div>{badge && <span className={`tool-badge ${badge === 'ON' ? 'is-on' : ''}`}>{badge}</span>}</div><h2>{title}</h2><p>{description}</p><button onClick={onClick}>{action}<Icon name="chevron" size={14} /></button></article>;
}

export default App;
