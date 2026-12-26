import re
import struct
import subprocess
import sys
from pathlib import Path


def sub(p, old, new):
    """Troca a primeira ocorrencia; para o build com mensagem clara se faltar."""
    f = Path(p)
    if not f.is_file():
        sys.exit("::error::extras.py: arquivo ausente: " + p)
    s = f.read_text(encoding="utf-8")
    if old not in s:
        sys.exit("::error::extras.py: trecho nao encontrado em %s: %r" % (p, old))
    f.write_text(s.replace(old, new, 1), encoding="utf-8")


J = "games/p5r/java/io/github/p5rrecomp/"
L = J + "Launcher.java"

sub(L, "root.addView(theme);", """root.addView(theme);
        if ("phantom".equals(readConfig(new File(dataDir(), "config.txt")).get("NX_TOUCH_THEME")))
            root.setBackgroundColor(0xFF3A0006);
        extra(root, t("Restaurar HUD", "Restore HUD"), 0);
        extra(root, t("Limpiar caché", "Clear cache"), 1);
        extra(root, t("Tiempo y novedades", "Play time and news"), 2);""")

sub(L, "    void save() {", """    void extra(android.view.ViewGroup root, final String title, final int what) {
        Button b = new Button(this);
        b.setAllCaps(false);
        b.setText(title);
        b.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (!hasAccess()) { askAccess(); return; }
                android.app.AlertDialog.Builder d = new android.app.AlertDialog.Builder(Launcher.this);
                d.setTitle(title);
                if (what == 2) {
                    long min = getSharedPreferences("p5r", 0).getLong("played", 0) / 60000;
                    d.setMessage((min / 60) + " h " + (min % 60) + " min\\n\\n" + t(
                            "Nuevo: pausa, mods, restaurar HUD, limpiar caché.",
                            "New: pause, mods, restore HUD, clear cache."));
                } else {
                    d.setNegativeButton(android.R.string.cancel, null);
                }
                d.setPositiveButton(android.R.string.ok, new android.content.DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(android.content.DialogInterface x, int w) {
                        if (what == 0) {
                            File f = new File(dataDir(), "config.txt");
                            java.util.Map<String, String> c = readConfig(f);
                            c.remove("NX_TOUCH_LAYOUT");
                            c.remove("NX_TOUCH_ALPHA");
                            writeConfig(f, c);
                        }
                        if (what == 1) new File(getFilesDir(), "vk_pipeline_cache.bin").delete();
                    }
                });
                d.show();
            }
        });
        root.addView(b);
    }

    void save() {""")

sub(J + "GameActivity.java", "    private void show() {", """    private long since;

    @Override
    protected void onResume() {
        super.onResume();
        since = android.os.SystemClock.elapsedRealtime();
    }

    @Override
    protected void onPause() {
        android.content.SharedPreferences p = getSharedPreferences("p5r", 0);
        long now = android.os.SystemClock.elapsedRealtime();
        p.edit().putLong("played", p.getLong("played", 0) + now - since).commit();
        super.onPause();
    }

    private void show() {""")

sub(J + "Lang.java", "        // Options\n", '''        // Options
        put("Restore HUD", "Restaurer le HUD", "HUD zurücksetzen", "Ripristina HUD", "Restaurar HUD", "HUDを初期化", "HUD 초기화", "恢复默认HUD", "恢復預設HUD");
        put("Clear cache", "Vider le cache", "Cache leeren", "Svuota cache", "Limpar cache", "キャッシュ削除", "캐시 삭제", "清除缓存", "清除快取");
        put("Play time and news", "Temps de jeu et nouveautés", "Spielzeit und Neues", "Tempo di gioco e novità", "Tempo de jogo e novidades", "プレイ時間と更新情報", "플레이 시간 및 새 소식", "游戏时间与更新", "遊戲時間與更新");
        put("New: pause, mods, restore HUD, clear cache.", "Nouveau : pause, mods, restaurer le HUD, vider le cache.", "Neu: Pause, Mods, HUD zurücksetzen, Cache leeren.", "Novità: pausa, mod, ripristino HUD, pulizia cache.", "Novidades: pausa, mods, restaurar HUD, limpar cache.", "新機能：ポーズ、MOD、HUD初期化、キャッシュ削除", "새 기능: 일시정지, 모드, HUD 초기화, 캐시 삭제", "新功能：暂停、模组、恢复HUD、清除缓存", "新功能：暫停、模組、恢復HUD、清除快取");
''')

# ---- segunda parte: guias, uma mao, papel de parede, musica, atalho, transicao, som
G = J + "GameActivity.java"
sub(G, "        d.setContentView(box);", """        d.setContentView(box);
        d.getWindow().setWindowAnimations(android.R.style.Animation_Dialog);
        final android.media.ToneGenerator tone = new android.media.ToneGenerator(android.media.AudioManager.STREAM_MUSIC, 40);
        tone.startTone(android.media.ToneGenerator.TONE_PROP_BEEP, 60);
        box.postDelayed(new Runnable() {
            @Override
            public void run() { tone.release(); }
        }, 200);""")

sub(L, 'extra(root, t("Restaurar HUD", "Restore HUD"), 0);', '''extra(root, t("Restaurar HUD", "Restore HUD"), 0);
        extra(root, t("Crear acceso directo", "Create shortcut"), 4);''')
sub(L, "if (what == 1) new File", """if (what == 4 && android.os.Build.VERSION.SDK_INT >= 26) {
                            android.content.pm.ShortcutManager m = getSystemService(android.content.pm.ShortcutManager.class);
                            m.requestPinShortcut(new android.content.pm.ShortcutInfo.Builder(Launcher.this, "play")
                                    .setShortLabel("P5R")
                                    .setIcon(android.graphics.drawable.Icon.createWithResource(Launcher.this, getApplicationInfo().icon))
                                    .setIntent(new Intent(Launcher.this, Launcher.class)
                                            .setAction(Intent.ACTION_VIEW).putExtra("play", true))
                                    .build(), null);
                        }
                        if (what == 1) new File""")
sub(L, "super.onResume();", """super.onResume();
        File song = new File(dataDir(), "music.mp3");
        if (music == null && song.isFile()) {
            music = android.media.MediaPlayer.create(this, android.net.Uri.fromFile(song));
            if (music != null) music.setLooping(true);
        }
        if (music != null) music.start();
        if (getIntent().getBooleanExtra("play", false)) {
            getIntent().removeExtra("play");
            getWindow().getDecorView().postDelayed(new Runnable() {
                @Override
                public void run() { if (play != null) play.performClick(); }
            }, 500);
        }""")
sub(L, "    void extra(", """    android.media.MediaPlayer music;

    @Override
    protected void onPause() {
        if (music != null) music.pause();
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (music != null) { music.release(); music = null; }
        super.onDestroy();
    }

    void extra(""")
sub(J + "Lang.java", "        // Options\n", '''        // Options
        put("Create shortcut", "Créer un raccourci", "Verknüpfung erstellen", "Crea scorciatoia", "Criar atalho", "ショートカット作成", "바로가기 만들기", "创建快捷方式", "建立捷徑");
''')

# ---- transicao Phantom Thieves: faixas diagonais que varrem a tela ao pausar
sub(G, "        d.show();\n    }\n\n    private void notes(", """        d.show();
        if ("phantom".equals(Launcher.readConfig(new File(Launcher.dataDir(), "config.txt")).get("NX_TOUCH_THEME")))
            slash(d);
    }

    private void slash(android.app.Dialog d) {
        final android.animation.ValueAnimator anim = android.animation.ValueAnimator.ofFloat(0f, 1f);
        final android.view.View v = new android.view.View(this) {
            final android.graphics.Paint paint = new android.graphics.Paint(1);
            final android.graphics.Path path = new android.graphics.Path();
            final int[] colors = {0xFFFFFFFF, 0xFF000000, 0xFFD90012};

            @Override
            protected void onDraw(android.graphics.Canvas c) {
                float t = (Float) anim.getAnimatedValue(), w = getWidth(), h = getHeight();
                for (int i = 0; i < 3; i++) {
                    float left = -2.2f * w + t * 3.8f * w - i * 0.12f * w;
                    path.reset();
                    path.moveTo(left + h * 0.5f, 0);
                    for (int k = 0; k <= 8; k++)  // borda dentada
                        path.lineTo(left + w * 1.4f + h * 0.5f * (1 - k / 8f) + (k % 2) * w * 0.06f, h * k / 8f);
                    path.lineTo(left, h);
                    path.close();
                    paint.setColor(colors[i]);
                    c.drawPath(path, paint);
                }
            }
        };
        d.addContentView(v, new android.view.ViewGroup.LayoutParams(-1, -1));
        anim.setDuration(550);
        anim.addUpdateListener(new android.animation.ValueAnimator.AnimatorUpdateListener() {
            @Override
            public void onAnimationUpdate(android.animation.ValueAnimator a) {
                v.invalidate();
                if (a.getAnimatedFraction() >= 1f) v.setVisibility(android.view.View.GONE);
            }
        });
        anim.start();
    }

    private void notes(""")

# ---- sem notas na pausa: tira o botao e o editor
s = open(G, encoding="utf-8").read()
s, n = re.subn(r'\n        item\(box, "\\ud83d\\uddd2".*?\n        \}\);', "", s, flags=re.S)
assert n == 1
a = s.index("    private void notes(")
z = s.index("    private void show() {")
if "private long since;" in s[a:z]:
    z = s.index("    private long since;")
open(G, "w", encoding="utf-8").write(s[:a] + s[z:])

# ---- tela preta/fechar ao jogar: cada partida comeca num processo limpo, sem pausa presa
sub(G, "    private void show() {", """    @Override
    protected void onCreate(android.os.Bundle state) {
        env("NX_PAUSED", "0");
        env("NX_TAP", "0");
        super.onCreate(state);
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (isFinishing()) Process.killProcess(Process.myPid());
    }

    private void show() {""")
sub(G, "    protected void onPause() {", '    protected void onPause() {\n        env("NX_PAUSED", "0");  // nunca segurar o jogo fora da tela')
# FPS: HUD parado nao e desenhado
I = "runtime/src/platform_android_input.cpp"
sub(I, "const float shade = ", "if (idle) return 0;\n    const float shade = ")

# ---- menu novo: topicos em cartoes, estilo Phantom Thieves
sub(L, "b.setText(title);", 'b.setText(title);\n        b.setTag("x" + what);')
sub(L, "setContentView(scroll);", """design(root, new View[] {title, status, play}, new View[] {edit, type, theme},
                new View[] {mods, saves, transRow}, new View[] {drvRow, logsRow});
        setContentView(scroll);""")
sub(L, "    void save() {", """    android.graphics.drawable.GradientDrawable shape(int color, int line) {
        android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(6));
        if (line != 0) g.setStroke(dp(1), line);
        return g;
    }

    void paint(View v) {
        if (v instanceof android.widget.Button && !(v instanceof android.widget.CompoundButton)) {
            android.widget.Button b = (android.widget.Button) v;
            b.setBackground(Phantom.slab(0xFF151515, 0xFFD90012));
            b.setTypeface(Phantom.font());
            b.setTextColor(0xFFFFFFFF);
            b.setAllCaps(false);
            b.setPadding(dp(14), dp(10), dp(14), dp(10));
        } else if (v instanceof android.widget.TextView) {
            ((android.widget.TextView) v).setTextColor(0xFFF2F2F2);
        }
        if (v instanceof android.view.ViewGroup && !(v instanceof android.widget.AdapterView)) {
            android.view.ViewGroup g = (android.view.ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) paint(g.getChildAt(i));
        }
    }

    void design(LinearLayout root, View[] top, View[] hud, View[] files, View[] system) {
        java.util.List<View> game = new java.util.ArrayList<View>(), h = new java.util.ArrayList<View>(),
                f = new java.util.ArrayList<View>(java.util.Arrays.asList(files)),
                s = new java.util.ArrayList<View>(java.util.Arrays.asList(system));
        h.addAll(java.util.Arrays.asList(hud));
        for (int i = 0; i < root.getChildCount(); i++) {
            View v = root.getChildAt(i);
            Object tag = v.getTag();
            if ("x0".equals(tag)) h.add(v);
            else if (tag instanceof String && ((String) tag).startsWith("x")) s.add(v);
            else if (!java.util.Arrays.asList(top).contains(v) && !h.contains(v) && !f.contains(v) && !s.contains(v))
                game.add(v);
        }
        root.removeAllViews();
        root.setBackground(Phantom.wall(new File(dataDir(), \"wallpaper.jpg\")));
        if (root.getParent() instanceof View) ((View) root.getParent()).setBackgroundColor(0xFF0B0B0B);
        for (View v : top) {
            paint(v);
            root.addView(v);
        }
        top[0].setBackgroundColor(0xFFD90012);
        top[0].setPadding(dp(16), dp(10), dp(16), dp(10));
        top[0].setRotation(-1.5f);
        top[2].setBackground(Phantom.slab(0xFFD90012, 0xFFFFFFFF));
        card(root, t("JUEGO", "GAME"), game);
        card(root, t("CONTROLES Y HUD", "CONTROLS AND HUD"), h);
        card(root, t("MODS Y PARTIDAS", "MODS AND SAVES"), f);
        card(root, t("SISTEMA", "SYSTEM"), s);
    }

    void card(LinearLayout root, String name, java.util.List<View> items) {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setBackground(shape(0xF0161616, 0xFFD90012));
        box.setPadding(dp(12), dp(10), dp(12), dp(12));
        android.widget.TextView head = new android.widget.TextView(this);
        head.setText(name);
        head.setTextSize(15);
        head.setTypeface(null, android.graphics.Typeface.BOLD_ITALIC);
        head.setTextColor(0xFFFF3040);
        head.setPadding(0, 0, 0, dp(8));
        box.addView(head);
        for (View v : items) {
            paint(v);
            box.addView(v);
        }
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = dp(16);
        root.addView(box, lp);
    }

    void save() {""")
sub(J + "Lang.java", "        // Options\n", '''        // Options
        put("GAME", "JEU", "SPIEL", "GIOCO", "JOGO", "ゲーム", "게임", "游戏", "遊戲");
        put("CONTROLS AND HUD", "COMMANDES ET HUD", "STEUERUNG UND HUD", "COMANDI E HUD", "CONTROLES E HUD", "操作とHUD", "조작 및 HUD", "控制与HUD", "控制與HUD");
        put("MODS AND SAVES", "MODS ET SAUVEGARDES", "MODS UND SPIELSTÄNDE", "MOD E SALVATAGGI", "MODS E SAVES", "MODとセーブ", "모드와 저장", "模组与存档", "模組與存檔");
        put("SYSTEM", "SYSTÈME", "SYSTEM", "SISTEMA", "SISTEMA", "システム", "시스템", "系统", "系統");
''')

# ---- conquistas (marcacao manual), com visual por HUD type
JAVA = r'''package io.github.p5rrecomp;

import android.app.Activity;
import android.app.Dialog;
import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.*;
import android.media.*;
import android.os.Handler;
import android.os.Looper;
import android.view.*;
import android.widget.*;
import java.io.*;

/** Somente leitura: o progresso vem de achievements/unlocked.txt, gravado pelo codigo nativo. */
final class Achievements {
    // ordem = ID interno do jogo: nome|como desbloquear
    static final String[] T = {
    "The Phenomenal Phantom Thief|Obtenha todos os troféus.",
    "Castle of Lust: Seized|Conclua o Palácio do castelo.", "Museum of Vanity: Repossessed|Conclua o Palácio do museu.",
    "Bank of Gluttony: Cleaned Out|Conclua o Palácio do banco.", "Pyramid of Wrath: Plundered|Conclua o Palácio da pirâmide.",
    "Spaceport of Greed: Obliterated|Conclua o Palácio do espaçoporto.", "Casino of Jealousy: Bankrupted|Conclua o Palácio do cassino.",
    "Cruiser of Pride: Capsized|Conclua o Palácio do cruzeiro.", "The Thorough Trickster|Conclua Mementos.",
    "Take Back the Future|Conclua todos os Palácios.", "The Path Chosen|Assista ao final.",
    "Spirit of Rebellion|Obtenha Arsène.", "Phantom Thieves: Assemble!|Forme seu grupo de ladrões.",
    "One Step at a Time|Complete um pedido em Mementos.", "A Most Studious Disguise|Tire a maior nota nas provas.",
    "Pure Perfection|Maximize todos os atributos sociais.", "Tokyo Tourist|Vá a um ponto de encontro com alguém.",
    "My Closest Partner|Inicie um relacionamento especial.", "True Confidence|Maximize um Confidant.",
    "Awakening the Phantom Thieves|Evolua a Persona de um aliado.", "I am Thou...|Obtenha uma Persona por negociação.",
    "Tactical Teamwork|Faça um Baton Pass.", "Let\u2019s Blow It Up|Derrote inimigos com a explosão de uma Disaster Shadow.",
    "You\u2019d Better Hang On!|Use o gancho.", "Technician|Cause um Technical.",
    "Talent Thief|Obtenha um acessório de habilidade de um governante.", "The Purpose of a Thief|Obtenha um Treasure Demon.",
    "It\u2019s Showtime!|Execute um ataque Showtime.", "Jose\u2019s Favorite Customer|Troque flores em Mementos.",
    "The Phantom Philatelist|Troque selos em Mementos.", "The Search for Power|Mude completamente a cognição de Mementos.",
    "The Deviated Cognition|Encontre uma anomalia em Mementos.", "Unsurpassed Rebel|Vença o Reaper.",
    "A Deadly Debut|Faça uma execução na guilhotina.", "Efficient Executioner|Faça uma execução em grupo.",
    "Intensive Training|Use incenso em uma Persona em Lockdown.", "Success Built on Sacrifice|Faça uma execução na forca.",
    "Accident-Prone|Faça uma execução durante um Fusion Alarm.", "A Grand Experiment|Faça uma execução na cadeira elétrica.",
    "Leblanc Buffer|Limpe o Leblanc.", "Punch That Clock!|Trabalhe em um emprego de meio período.",
    "Batter Up!|Acerte uma rebatida.", "Getting the Vapors|Não aguente o calor na casa de banho.",
    "Easy Money|Ganhe na loteria.", "Going Against the Crane|Ganhe um prêmio na máquina de garra.",
    "Trash Into Treasure|Venda roupas usadas.", "Dartslinger|Jogue dardos.", "A Hustler\u2019s Journey|Jogue bilhar.",
    "A Night in Kichijoji|Vá ao clube de jazz.", "A Serene Experience|Medite no templo.",
    "Professional Modification|Personalize uma arma.", "Angler\u2019s Debut|Passe o tempo no lago de pesca.",
    "Master of Akihabara|Peça o menu especial no maid café."};

    // o estilo segue o "Tipo de HUD" do menu, relido a cada lista e notificacao
    static String style() {
        String v = Launcher.readConfig(new File(Launcher.dataDir(), "config.txt")).get("NX_TOUCH_STYLE");
        return "playstation".equals(v) || "switch".equals(v) ? v : "xbox";
    }
    static boolean ps() { return style().equals("playstation"); }
    static boolean xbox() { return style().equals("xbox"); }

    // indice 0 = conclusao: platina (PS), Mythic (Xbox) ou 100% (Switch)
    static String name(int i) {
        if (i == 0 && !ps()) return xbox() ? "Mythic Achievement" : "100%";
        return T[i].split("\\|")[0];
    }
    static String how(int i) {
        if (i == 0 && !ps()) return "Desbloqueie todas as 52 conquistas.";
        return T[i].split("\\|")[1];
    }

    static int tier(int i) {  // 0 bronze, 1 prata, 2 ouro, 3 conclusao
        if (i == 0) return 3;
        if (i == 10) return 2;
        return i == 14 || i == 15 || i == 17 || i == 18 || i == 25 || i == 30 || i == 32 ? 1 : 0;
    }
    static int points(int i) { return new int[] {15, 40, 60, 0}[tier(i)]; }  // 52 somam 1000G

    static int color(int i) {
        if (ps()) return new int[] {0xFFE4824B, 0xFFDDE3EE, 0xFFFFD400, 0xFF7CE8FF}[tier(i)];
        if (xbox()) return i == 0 ? 0xFFB77BFF : 0xFF35C235;
        return i == 0 ? 0xFFFFD400 : 0xFFFF3B46;
    }

    static int percent(long m) { return Long.bitCount(m & ~1L) * 100 / 52; }

    static long mask() {
        try (BufferedReader r = new BufferedReader(new FileReader(
                new File(Launcher.dataDir(), "achievements/unlocked.txt")))) {
            long m = Long.parseLong(r.readLine().trim(), 16) & 0x001FFFFFFFFFFFFFL;
            long all = 0x001FFFFFFFFFFFFEL;
            if ((m & all) == all) m |= 1;
            return m;
        } catch (Exception e) { return 0; }  // ausente ou invalido: nada desbloqueado
    }

    // arte e sons do proprio usuario tem prioridade sobre os desenhados aqui
    static File custom(String path) { return new File(Launcher.dataDir(), "achievements/" + path); }

    static void emblem(Canvas c, int i, float x, float y, float s, boolean on) {
        Paint p = new Paint(3);
        Bitmap b = on ? BitmapFactory.decodeFile(custom("icons/trophy_" + i + ".png").getPath()) : null;
        if (b != null) { c.drawBitmap(b, null, new RectF(x - s, y - s, x + s, y + s), p); return; }
        p.setColor(on ? color(i) : 0xFF3A3A3A);
        float cy = y;
        if (ps()) {  // taca: metal do nivel
            c.drawArc(new RectF(x - s * .75f, y - s * 1.6f, x + s * .75f, y + s * .4f), 0, 180, true, p);
            c.drawRect(x - s * .12f, y + s * .3f, x + s * .12f, y + s * .75f, p);
            c.drawRect(x - s * .5f, y + s * .7f, x + s * .5f, y + s, p);
            cy = y - s * .25f;
        } else if (xbox()) {
            c.drawCircle(x, y, s, p);
            if (i == 0) {  // moldura dupla do Mythic
                Paint ring = new Paint(1);
                ring.setStyle(Paint.Style.STROKE);
                ring.setStrokeWidth(s * .09f);
                ring.setColor(on ? 0xFFFFD400 : 0xFF666666);
                c.drawCircle(x, y, s * 1.13f, ring);
            }
        } else {
            c.drawRoundRect(new RectF(x - s, y - s, x + s, y + s), s * .35f, s * .35f, p);
            if (i == 0) {
                text(c, "100%", x - s * .85f, y + s * .25f, s * .75f, 0xFF0B0B0B, s * 1.7f);
                return;
            }
        }
        float k0 = ps() ? .55f : .82f;
        int n = 3 + i % 7;
        float inner = .22f + (i / 7) * .07f;
        Path path = new Path();
        for (int k = 0; k < n * 2; k++) {
            double a = Math.PI * k / n - Math.PI / 2;
            float r = s * k0 * (k % 2 == 0 ? 1f : Math.min(inner, .76f) / .85f);
            float px = x + (float) Math.cos(a) * r, py = cy + (float) Math.sin(a) * r;
            if (k == 0) path.moveTo(px, py); else path.lineTo(px, py);
        }
        path.close();
        p.setColor(on ? 0xFF0B0B0B : 0xFF5A5A5A);
        c.drawPath(path, p);
    }

    static void text(Canvas c, String s, float x, float y, float size, int color, float max) {
        Paint p = new Paint(1);
        p.setTypeface(Phantom.font());
        p.setTextSize(size);
        p.setColor(color);
        float w = p.measureText(s);
        if (w > max) p.setTextSize(size * max / w);
        c.drawText(s, x, y, p);
    }

    /** Cartao de um trofeu: usado na lista e na notificacao. */
    static final class Card extends View {
        final int i;
        final boolean on, popup;

        Card(Context c, int i, boolean on, boolean popup) {
            super(c);
            this.i = i;
            this.on = on;
            this.popup = popup;
        }

        @Override
        protected void onMeasure(int w, int h) {
            setMeasuredDimension(MeasureSpec.getSize(w), (int) (92 * getResources().getDisplayMetrics().density));
        }

        @Override
        protected void onDraw(Canvas c) {
            float w = getWidth(), h = getHeight(), u = h / 92f;
            Paint p = new Paint(1);
            RectF box = new RectF(4 * u, 6 * u, w - 4 * u, h - 6 * u);
            float round = (xbox() ? 40 : ps() ? 8 : 18) * u;
            p.setColor(!on ? 0xFF121212 : ps() ? 0xFF1B2030 : xbox() ? 0xFF10240F : 0xFFB8000F);
            c.drawRoundRect(box, round, round, p);
            if (on) {  // faixa inclinada Phantom Thieves
                Path cut = new Path();
                cut.moveTo(w * .80f, 7 * u);
                cut.lineTo(w * .86f, 7 * u);
                cut.lineTo(w * .78f, h - 7 * u);
                cut.lineTo(w * .72f, h - 7 * u);
                cut.close();
                p.setColor(ps() ? 0x55D90012 : 0x44FFFFFF);
                c.drawPath(cut, p);
            }
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth((i == 0 ? 4 : 2.5f) * u);
            p.setColor(on ? color(i) : 0xFF555555);
            c.drawRoundRect(box, round, round, p);
            emblem(c, i, 46 * u, h / 2, 27 * u, on);
            float max = w - 122 * u;
            String[] tiers = {"BRONZE", "PRATA", "OURO", "PLATINA"};
            String label = ps() ? "TROFÉU OBTIDO \u00b7 " + tiers[tier(i)]
                    : xbox() ? (i == 0 ? "CONQUISTA MÍTICA" : "CONQUISTA DESBLOQUEADA \u00b7 " + points(i) + "G")
                    : "CONQUISTA DESBLOQUEADA \u00b7 " + percent(mask()) + "%";
            if (popup) text(c, label, 94 * u, 28 * u, 12 * u, color(i), max);
            else if (i != 0 && !style().equals("switch"))
                text(c, ps() ? tiers[tier(i)] : points(i) + "G", 94 * u, 20 * u, 10 * u, color(i), max);
            text(c, name(i), 94 * u, (popup ? 50 : 40) * u, 18 * u, on ? 0xFFFFFFFF : 0xFFC4C4C4, max);
            text(c, how(i), 94 * u, (popup ? 70 : 64) * u, 12 * u, on ? 0xFFEEEEEE : 0xFF8E8E8E, max);
            if (on) return;
            // correntes cruzadas nas bordas e cadeado, sem cobrir o nome
            p.setStrokeWidth(2.2f * u);
            p.setColor(0xFF7A7A7A);
            for (float x = 6 * u; x < w - 24 * u; x += 15 * u) {
                c.drawOval(new RectF(x, 3 * u, x + 18 * u, 12 * u), p);
                c.drawOval(new RectF(x, h - 13 * u, x + 18 * u, h - 4 * u), p);
            }
            p.setColor(0xFFBBBBBB);
            c.drawArc(new RectF(38 * u, h / 2 - 17 * u, 54 * u, h / 2 + 3 * u), 180, 180, false, p);
            p.setStyle(Paint.Style.FILL);
            c.drawRect(34 * u, h / 2 - 7 * u, 58 * u, h / 2 + 13 * u, p);
        }
    }

    static void show(Activity a) {
        long m = mask();
        LinearLayout box = new LinearLayout(a);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setBackgroundColor(0xFF070707);
        box.setPadding(24, 24, 24, 24);
        int total = ps() ? 53 : 52;
        int n = Long.bitCount(ps() ? m : m & ~1L);
        int score = 0;
        for (int i = 1; i <= 52; i++) if ((m >> i & 1) != 0) score += points(i);
        String head = ps() ? "TROFÉUS  " + n + "/53  (" + n * 100 / 53 + "%)"
                : xbox() ? "CONQUISTAS  " + n + "/52  \u00b7  " + score + "/1000 G"
                : "CONQUISTAS  " + n + "/52  (" + percent(m) + "%)";
        box.addView(Phantom.title(a, head));
        ProgressBar bar = new ProgressBar(a, null, android.R.attr.progressBarStyleHorizontal);
        bar.setMax(total);
        bar.setProgress(n);
        bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xFFD90012));
        box.addView(bar);
        String[] groups = {ps() ? "PLATINA" : xbox() ? "MYTHIC" : "100%", "PALÁCIOS E HISTÓRIA", "A VIDA DE UM LADRÃO", "VELVET ROOM", "TÓQUIO"};
        int[] start = {0, 1, 11, 33, 39, 53};
        for (int g = 0; g < groups.length; g++) {
            box.addView(Phantom.title(a, groups[g]));
            for (int i = start[g]; i < start[g + 1]; i++) box.addView(new Card(a, i, (m >> i & 1) != 0, false));
        }
        ScrollView scroll = new ScrollView(a);
        scroll.addView(box);
        Dialog d = new Dialog(a, android.R.style.Theme_Black_NoTitleBar_Fullscreen);
        d.setContentView(scroll);
        d.show();
    }

    // ---- notificacoes em tempo real: uma por vez; "notified" e separado do progresso
    static final Handler main = new Handler(Looper.getMainLooper());
    static Activity game;
    static View shown;

    static final Runnable poll = new Runnable() {
        @Override
        public void run() {
            if (game == null) return;
            if (shown == null && game.getWindow().getDecorView().getWindowToken() != null) {
                SharedPreferences p = game.getSharedPreferences("trophy_notified", 0);
                long m = mask();
                for (int k = 1; k <= 53; k++) {
                    int i = k % 53;  // a platina (0) por ultimo
                    if ((m >> i & 1) != 0 && !p.getBoolean("n" + i, false)) { pop(i); break; }
                }
            }
            main.postDelayed(this, 500);
        }
    };

    static void start(Activity a) {
        game = a;
        main.removeCallbacks(poll);
        main.postDelayed(poll, 1500);
    }

    static void stop() {
        main.removeCallbacks(poll);
        main.removeCallbacks(out);
        remove();
        game = null;
    }

    static void remove() {
        if (shown != null) try { game.getWindowManager().removeViewImmediate(shown); }
        catch (IllegalArgumentException ignored) { }
        shown = null;
    }

    static int current;
    static final Runnable out = new Runnable() {
        @Override
        public void run() {
            if (shown == null) return;
            // so conta como apresentada depois do tempo completo na tela
            game.getSharedPreferences("trophy_notified", 0).edit().putBoolean("n" + current, true).commit();
            View v = ((FrameLayout) shown).getChildAt(0);
            v.animate().alpha(0).translationY(xbox() ? v.getHeight() : -v.getHeight()).setDuration(250).withEndAction(new Runnable() {
                @Override
                public void run() { if (game != null) remove(); }
            });
        }
    };

    static void pop(int i) {
        float d = game.getResources().getDisplayMetrics().density;
        int width = (int) Math.min(420 * d, game.getResources().getDisplayMetrics().widthPixels * .9f);
        WindowManager.LayoutParams lp = new WindowManager.LayoutParams(width, (int) (92 * d),
                WindowManager.LayoutParams.TYPE_APPLICATION_PANEL,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE,
                PixelFormat.TRANSLUCENT);
        lp.token = game.getWindow().getDecorView().getWindowToken();
        lp.gravity = xbox() ? Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL
                : ps() ? Gravity.TOP | Gravity.RIGHT : Gravity.TOP | Gravity.LEFT;
        FrameLayout frame = new FrameLayout(game);
        Card card = new Card(game, i, true, true);
        frame.addView(card);
        if (xbox()) card.setTranslationY(92 * d);
        else card.setTranslationX(ps() ? width : -width);
        try { game.getWindowManager().addView(frame, lp); }
        catch (RuntimeException e) { return; }  // janela indisponivel: tenta de novo
        shown = frame;
        current = i;
        card.animate().translationX(0).translationY(0).setDuration(380)
                .setInterpolator(new android.view.animation.OvershootInterpolator(1.4f));
        sound(i);
        main.postDelayed(out, 3600);
    }

    static void sound(int i) {
        File f = custom("sounds/trophy_" + i + ".ogg");
        if (f.isFile()) {
            MediaPlayer m = MediaPlayer.create(game, android.net.Uri.fromFile(f));
            if (m != null) {
                m.setOnCompletionListener(new MediaPlayer.OnCompletionListener() {
                    @Override
                    public void onCompletion(MediaPlayer x) { x.release(); }
                });
                m.start();
                return;
            }
        }
        int[] scale = {523, 587, 659, 784, 880, 1047, 1175, 1319};
        int[] notes = i == 0 ? new int[] {523, 659, 784, 1047, 784, 1047, 1568}
                : new int[] {scale[i % 8], scale[(i / 8 + 2) % 8], scale[(i + i / 8 + 4) % 8], 1568};
        double pitch = ps() ? 1 : xbox() ? .75 : 1.25;
        int rate = 22050, len = rate / 10;
        short[] pcm = new short[len * notes.length];
        for (int k = 0; k < pcm.length; k++) {
            double fade = 1.0 - (k % len) / (double) len, w = 2 * Math.PI * pitch * notes[k / len] * k / rate;
            pcm[k] = (short) (7000 * fade * (Math.sin(w) + .3 * Math.sin(2 * w)));
        }
        final AudioTrack t = new AudioTrack(AudioManager.STREAM_MUSIC, rate, AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT, pcm.length * 2, AudioTrack.MODE_STATIC);
        t.write(pcm, 0, pcm.length);
        t.play();
        main.postDelayed(new Runnable() {
            @Override
            public void run() { t.release(); }
        }, 900);
    }
}
'''
open(J + "Achievements.java", "w", encoding="utf-8").write(JAVA)
sub(L, 'extra(root, t("Crear acceso directo"', '''extra(root, t("Logros", "Achievements"), 5);
        extra(root, t("Crear acceso directo"''')
sub(L, "if (!hasAccess()) { askAccess(); return; }\n                android.app.AlertDialog.Builder d",
       "if (!hasAccess()) { askAccess(); return; }\n                if (what == 5) { Achievements.show(Launcher.this); return; }\n                android.app.AlertDialog.Builder d")
sub(G, "        android.widget.TextView icon =", r'''        item(box, "\ud83c\udfc6", new android.view.View.OnClickListener() {
            @Override
            public void onClick(android.view.View v) { Achievements.show(GameActivity.this); }
        });
        android.widget.TextView icon =''')
sub(J + "Lang.java", "        // Options\n", '        // Options\n        put("Achievements", "Succès", "Erfolge", "Obiettivi", "Conquistas", "実績", "업적", "成就", "成就");\n')

# ---- visual, emblemas, perfis de HUD e Fork Tutorial
PHANTOM = r'''package io.github.p5rrecomp;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.DialogInterface;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Typeface;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.widget.TextView;
import java.io.File;
import java.util.Map;

final class Phantom {
    static boolean pt() {
        String l = Launcher.readConfig(new File(Launcher.dataDir(), "config.txt")).get("language");
        if (l == null || l.length() == 0 || l.equals("auto")) l = Lang.device();
        return l.startsWith("pt");
    }

    static Typeface font() { return Typeface.create("sans-serif-condensed", Typeface.BOLD_ITALIC); }

    static TextView title(Context c, String text) {
        TextView v = new TextView(c);
        v.setText(text);
        v.setTextSize(18);
        v.setTextColor(-1);
        v.setTypeface(font());
        v.setPadding(30, 10, 30, 10);
        v.setBackground(slab(0xFFD90012, 0xFFFFFFFF));
        return v;
    }

    static Drawable wall(File f) {
        if (f.isFile()) {
            android.graphics.BitmapFactory.Options o = new android.graphics.BitmapFactory.Options();
            o.inJustDecodeBounds = true;
            android.graphics.BitmapFactory.decodeFile(f.getPath(), o);
            o.inSampleSize = 1;
            while (Math.max(o.outWidth, o.outHeight) / o.inSampleSize > 1920) o.inSampleSize *= 2;
            o.inJustDecodeBounds = false;
            android.graphics.Bitmap b = android.graphics.BitmapFactory.decodeFile(f.getPath(), o);
            if (b != null) return new BitmapDrawable(android.content.res.Resources.getSystem(), b);
        }
        return new ColorDrawable(0xFF0B0B0B);
    }

    // painel inclinado com borda irregular
    static Drawable slab(final int fill, final int line) {
        return new Drawable() {
            final Paint p = new Paint(1);
            final Path path = new Path();

            @Override
            public void draw(Canvas c) {
                float l = getBounds().left, t = getBounds().top, r = getBounds().right, b = getBounds().bottom;
                float k = Math.min(24, (b - t) * 0.25f);
                path.reset();
                path.moveTo(l + k, t + 2);
                path.lineTo(r - 2, t + k * 0.4f);
                path.lineTo(r - k, b - 2);
                path.lineTo(l + 2, b - k * 0.5f);
                path.close();
                p.setStyle(Paint.Style.FILL);
                p.setColor(fill);
                c.drawPath(path, p);
                p.setStyle(Paint.Style.STROKE);
                p.setStrokeWidth(3);
                p.setColor(line);
                c.drawPath(path, p);
            }

            @Override public void setAlpha(int a) { p.setAlpha(a); }
            @Override public void setColorFilter(android.graphics.ColorFilter f) { p.setColorFilter(f); }
            @Override public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }
        };
    }

    /** Estrela unica por indice; cadeado quando bloqueada. */
    static final class Emblem extends android.view.View {
        final int id, color;
        final boolean locked;
        final Paint p = new Paint(1);
        final Path path = new Path();

        Emblem(Context c, int id, int color, boolean locked) {
            super(c);
            this.id = id;
            this.color = color;
            this.locked = locked;
        }

        @Override
        protected void onDraw(Canvas c) {
            float s = Math.min(getWidth(), getHeight()) / 2f;
            c.translate(getWidth() / 2f, getHeight() / 2f);
            p.setStyle(Paint.Style.FILL);
            p.setColor(locked ? 0xFF262626 : color);
            c.drawCircle(0, 0, s, p);
            if (locked) {
                p.setColor(0xFF8A8A8A);
                c.drawRect(-s * .42f, -s * .05f, s * .42f, s * .55f, p);
                p.setStyle(Paint.Style.STROKE);
                p.setStrokeWidth(s * .14f);
                c.drawArc(new android.graphics.RectF(-s * .28f, -s * .5f, s * .28f, s * .15f), 180, 180, false, p);
                return;
            }
            int points = 3 + id % 7;
            float inner = .24f + (id / 7) * .075f;
            path.reset();
            for (int i = 0; i < points * 2; i++) {
                double a = Math.PI * i / points - Math.PI / 2;
                float r = s * (i % 2 == 0 ? .85f : Math.min(inner, .78f));
                if (i == 0) path.moveTo((float) Math.cos(a) * r, (float) Math.sin(a) * r);
                else path.lineTo((float) Math.cos(a) * r, (float) Math.sin(a) * r);
            }
            path.close();
            p.setColor(0xFF0B0B0B);
            c.drawPath(path, p);
        }
    }

    // ---- perfis de HUD: copia as chaves NX_TOUCH_* do config.txt
    static final String[] KEYS = {"NX_TOUCH_STYLE", "NX_TOUCH_THEME", "NX_TOUCH_LAYOUT", "NX_TOUCH_ALPHA"};

    static void profiles(final Activity a) {
        String save = pt() ? "Salvar no perfil " : "Save to profile ";
        String load = pt() ? "Carregar perfil " : "Load profile ";
        new AlertDialog.Builder(a, android.R.style.Theme_Material_Dialog_Alert)
            .setItems(new String[] {save + 1, save + 2, save + 3, load + 1, load + 2, load + 3},
                    new DialogInterface.OnClickListener() {
                @Override
                public void onClick(DialogInterface d, int w) {
                    File cfg = new File(Launcher.dataDir(), "config.txt");
                    Map<String, String> c = Launcher.readConfig(cfg);
                    android.content.SharedPreferences s = a.getSharedPreferences("hud" + (w % 3), 0);
                    if (w < 3) {
                        android.content.SharedPreferences.Editor e = s.edit().clear().putBoolean("used", true);
                        for (String k : KEYS) if (c.get(k) != null) e.putString(k, c.get(k));
                        e.apply();
                    } else if (s.getBoolean("used", false)) {
                        for (String k : KEYS) {
                            String v = s.getString(k, null);
                            if (v == null) c.remove(k); else c.put(k, v);
                        }
                        if (Launcher.writeConfig(cfg, c)) a.recreate();
                    } else android.widget.Toast.makeText(a, pt() ? "Perfil vazio" : "Empty profile", 0).show();
                }
            }).show();
    }

    static void tutorial(final Activity a) {
        final boolean p = pt();
        final String[] topics = p ? new String[] {"Conquistas", "HUDs e perfis", "Controles e pausa", "Mods", "Personalização"}
                : new String[] {"Achievements", "HUDs and profiles", "Controls and pause", "Mods", "Customization"};
        final String[] text = p ? new String[] {
            "Desbloqueiam sozinhas, lidas do jogo. Ao carregar um save com progresso, as notificações aparecem uma por vez, só na primeira vez. Cadeado e corrente = bloqueada. O estilo segue o Tipo de HUD.",
            "1. Escolha Tipo de HUD e Tema.\n2. No editor, ajuste posição, tamanho e opacidade e salve.\n3. Em Perfis de HUD, guarde até 3 layouts.",
            "Toque curto no HOME: pausa.\nSegure o HOME por 1 segundo: confirmação para voltar ao início (o que não foi salvo se perde).",
            "Cada pasta dentro de mods é um mod. Ligue ou desligue pelo botão Mods; conflitos de arquivos são avisados.",
            "Na pasta de dados do app:\nwallpaper.jpg: fundo do menu\nmusic.mp3: música do menu\nachievements/icons/trophy_N.png e sounds/trophy_N.ogg: sua arte e som (N de 0 a 52)"}
            : new String[] {
            "They unlock on their own, read from the game. Loading a save with progress shows each notification once. Padlock and chains = locked. The style follows the HUD type.",
            "1. Pick HUD type and Theme.\n2. In the editor, adjust position, size and opacity, then save.\n3. HUD profiles keeps up to 3 layouts.",
            "Tap HOME: pause.\nHold HOME for 1 second: confirm return to the menu (unsaved progress is lost).",
            "Each folder inside mods is a mod. Toggle them with the Mods button; file conflicts are reported.",
            "In the app data folder:\nwallpaper.jpg: menu background\nmusic.mp3: menu music\nachievements/icons/trophy_N.png and sounds/trophy_N.ogg: your art and sound (N 0 to 52)"};
        new AlertDialog.Builder(a, android.R.style.Theme_Material_Dialog_Alert)
            .setTitle("Fork Tutorial")
            .setItems(topics, new DialogInterface.OnClickListener() {
                @Override
                public void onClick(DialogInterface d, final int i) {
                    Emblem icon = new Emblem(a, i + 8, 0xFFD90012, false);
                    icon.setMinimumHeight(160);
                    new AlertDialog.Builder(a, android.R.style.Theme_Material_Dialog_Alert)
                        .setTitle(topics[i]).setMessage(text[i]).setView(icon)
                        .setPositiveButton("OK", null).show();
                }
            }).show();
    }
}
'''
Path(J + "Phantom.java").write_text(PHANTOM, encoding="utf-8")

sub(L, 'extra(root, t("Crear acceso directo"', '''extra(root, t("Perfiles de HUD", "HUD profiles"), 6);
        extra(root, "Fork Tutorial", 7);
        extra(root, t("Crear acceso directo"''')
sub(L, "if (what == 5)", "if (what == 6) { save(); Phantom.profiles(Launcher.this); return; }\n                if (what == 7) { Phantom.tutorial(Launcher.this); return; }\n                if (what == 5)")
sub(J + "Lang.java", "        // Options\n", '        // Options\n        put("HUD profiles", "Profils HUD", "HUD-Profile", "Profili HUD", "Perfis de HUD", "HUDプロファイル", "HUD 프로필", "HUD 方案", "HUD 設定檔");\n')

# ---- pausa sem emojis
sub(G, r'item(box, "\u25b6",', 'item(box, Phantom.pt() ? "CONTINUAR" : "RESUME",')
sub(G, r'item(box, "\ud83c\udfc6",', 'item(box, Phantom.pt() ? "CONQUISTAS" : "ACHIEVEMENTS",')
sub(G, r'icon.setText("  \u23f8");', 'icon.setText("  PAUSE");\n        icon.setTypeface(Phantom.font());')
print("extras.py: OK")

# ---- notificacoes so durante o jogo
sub(G, "since = android.os.SystemClock.elapsedRealtime();", "since = android.os.SystemClock.elapsedRealtime();\n        Achievements.start(this);")
sub(G, "    protected void onPause() {", "    protected void onPause() {\n        Achievements.stop();")

# ---- detector nativo
# Enderecos e assinaturas: games/p5r/p5r_achievements.cpp de Chakeyy/p5r-android (GPL-3.0).
CPP = r'''// SPDX-License-Identifier: GPL-3.0-only
// Trophy addresses and signatures from Chakeyy/p5r-android (C) 2026 Chakeyy.
#include <cstdio>
#include <string>
#include <sys/stat.h>
#include <nx/runtime.h>
#include "platform.h"

namespace p5r_trophies {
namespace {
constexpr uint64_t kValid = 0x001FFFFFFFFFFFFFull;
uint64_t g_mask_addr = 0, g_mask = 0, g_saved = 0;
int g_div = 0;

std::string dir() { return nx::plat::data_root() + "/achievements"; }

void flush() {
    if (g_mask == g_saved) return;
    mkdir(dir().c_str(), 0755);
    const std::string path = dir() + "/unlocked.txt", tmp = path + ".tmp";
    FILE* f = std::fopen(tmp.c_str(), "wb");
    if (!f) return;
    const bool ok = std::fprintf(f, "%llx\n", static_cast<unsigned long long>(g_mask)) > 0;
    if (std::fclose(f) == 0 && ok && std::rename(tmp.c_str(), path.c_str()) == 0) g_saved = g_mask;
}

void unlock_hook(nx::CPU& c) {
    const int id = int(c.x[0]);
    if (id < 1 || id > 52) return;
    g_mask |= 1ull << id;
    flush();
}

uint64_t branch(uint64_t pc, uint32_t i) {
    return pc + int64_t(int32_t(i << 6) >> 6) * 4;
}
}  // namespace

void init(uint64_t base, uint64_t text) {
    if (FILE* f = std::fopen((dir() + "/unlocked.txt").c_str(), "rb")) {
        unsigned long long v = 0;
        if (std::fscanf(f, "%llx", &v) == 1) g_mask = g_saved = v & kValid;
        std::fclose(f);
    }
    uint64_t stub = 0;
    const uint64_t us = base + 0x1071280ull, us_b = base + 0x0cb5a08ull;  // US 1.0.0
    if (0x1071280ull < text && nx::ld<uint32_t>(us) == 0xd65f03c0u && (nx::ld<uint32_t>(us_b) >> 26) == 5u &&
        branch(us_b, nx::ld<uint32_t>(us_b)) == us) {
        stub = us;
        g_mask_addr = base + 0x2286520ull;
    } else {  // outras regioes: procura pela assinatura
        for (uint64_t off = 8; off + 80 < text && !stub; off += 4) {
            const uint64_t pc = base + off;
            if (nx::ld<uint32_t>(pc) != 0x71019260u) continue;
            bool orr = false, str = false;
            for (int k = 1; k <= 18; k++) {
                const uint32_t n = nx::ld<uint32_t>(pc + k * 4);
                if (n == 0xaa090149u) orr = true;
                else if (n == 0xf9004109u) str = true;
                else if (orr && str && (n >> 26) == 5u) {
                    const uint64_t d = branch(pc + k * 4, n);
                    if (d > base && d - base < text && nx::ld<uint32_t>(d) == 0xd65f03c0u) stub = d;
                    break;
                }
            }
            const uint32_t bl = nx::ld<uint32_t>(pc - 8);
            if (!stub || (bl >> 26) != 0x25u) continue;
            const uint64_t get = branch(pc - 8, bl);
            if (get <= base || get - base + 12 >= text) continue;
            const uint32_t a = nx::ld<uint32_t>(get), b = nx::ld<uint32_t>(get + 4);
            if ((a & 0x9f000000u) != 0x90000000u || (b & 0xffc00000u) != 0x91000000u) continue;
            const int64_t hi = int64_t(int32_t(a << 8) >> 13), lo = (a >> 29) & 3;
            g_mask_addr = (get & ~0xFFFull) + ((hi * 4 + lo) * 4096) + ((b >> 10) & 0xfffu) + 0x80u;
        }
    }
    const bool hooked = stub && nx::hook_function(stub, unlock_hook);
    nx::log("p5r trophies: stub=%d hooked=%d mask=%d", stub != 0, hooked, g_mask_addr != 0);
}

// uma vez por quadro; le a mascara a cada 30 (cobre o save carregado)
void tick() {
    if (!g_mask_addr || ++g_div < 30) return;
    g_div = 0;
    const uint64_t raw = nx::ld<uint64_t>(g_mask_addr);
    if (raw != ~0ull) g_mask |= raw & kValid;
    flush();
}
}  // namespace p5r_trophies
'''
Path("games/p5r/p5r_trophies.cpp").write_text(CPP, encoding="utf-8")  # o CMake inclui games/p5r/*.cpp
GC = "games/p5r/game.cpp"
sub(GC, '#include "platform.h"\n', '#include "platform.h"\n\nnamespace p5r_trophies { void init(uint64_t base, uint64_t text); void tick(); }\n')
sub(GC, "void interval_setter_hook(CPU& c) {\n", "void interval_setter_hook(CPU& c) {\n    ::p5r_trophies::tick();\n")
sub(GC, "g_main_base = m->base;\n", "g_main_base = m->base;\n        ::p5r_trophies::init(m->base, m->info ? m->info->text_size : 0x13187f0u);\n")

# ---- HUD Phantom Thieves: uma silhueta e paleta por controle
F = "tools/shaders/present/overlay.frag"
sub(F, "if (pt && !menu) sd += jag;", '''if (pt && !menu) {
if (dpad || shoulder) sd += jag;
else if (sw) sd = box(vec2(u.x + .22 * u.y, u.y), vec2(.8, .84), .05) + .4 * jag;
else if (ps) sd = max((abs(u.x + .12 * u.y) + abs(u.y - .12 * u.x)) * .74 - .92, r - 1.04);
else sd = r - 1.0 + 2.2 * jag;
}''')
sub(F, '''FILL(sd, vec3(1.), vis)
FILL(sd + .08, pressed ? gold : red, vis)
FILL(sd + .21, vec3(.02), vis)
FILL(abs(sd + .28) - .022, gold, vis)''', '''if (sw) {
FILL(sd - .08, vec3(0.), vis)
FILL(sd, vec3(1.), vis)
FILL(sd + .11, pressed ? gold : vec3(1., .0, .05), vis)
FILL(max(sd + .2, -(u.x + u.y + .55)), vec3(.02), vis)
} else if (ps) {
FILL(sd, vec3(.02), vis)
FILL(sd + .07, pressed ? gold : vec3(.95, 0., .06), vis)
FILL(sd + .2, vec3(.02), vis)
FILL(abs(sd + .13) - .02, vec3(1.), vis)
} else {
FILL(sd, vec3(1.), vis)
FILL(sd + .08, pressed ? gold : red, vis)
FILL(sd + .22, vec3(.02), vis)
FILL(abs(sd + .3) - .025, gold, vis)
}''')
subprocess.run(["glslangValidator", "-V", F, "-o", "/tmp/o2.spv"], check=True)
words = ",".join(hex(w) for (w,) in struct.iter_unpack("<I", Path("/tmp/o2.spv").read_bytes()))
inc = Path("runtime/src/nvn/nvn_present_spirv.inc")
new, n = re.subn(r"(kOverlayFragment\[\] = \{).*?(\};)", lambda m: m[1] + words + m[2], inc.read_text(), flags=re.S)
if n != 1:
    sys.exit("::error::extras.py: shader do HUD nao encontrado no .inc")
inc.write_text(new)
print("conquistas e HUD: OK")

# ---- upgrade: efeitos, creditos, livro-tutorial e camera com toque duplo
FX = r'''package io.github.p5rrecomp;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.*;
import android.media.*;
import android.os.*;
import android.view.*;
import android.widget.*;

final class Fx {
    static void blip(int hz) {
        short[] s = new short[1323];
        for (int i = 0; i < s.length; i++)
            s[i] = (short) (5000 * (1 - i / (double) s.length) * Math.sin(2 * Math.PI * hz * i / 22050));
        try {
            final AudioTrack t = new AudioTrack(AudioManager.STREAM_MUSIC, 22050, AudioFormat.CHANNEL_OUT_MONO,
                    AudioFormat.ENCODING_PCM_16BIT, s.length * 2, AudioTrack.MODE_STATIC);
            t.write(s, 0, s.length);
            t.play();
            new Handler(Looper.getMainLooper()).postDelayed(new Runnable() {
                @Override public void run() { t.release(); }
            }, 250);
        } catch (RuntimeException ignored) { }
    }

    static void press(View b) {
        b.setOnTouchListener(new View.OnTouchListener() {
            @Override
            public boolean onTouch(View v, MotionEvent e) {
                int a = e.getActionMasked();
                if (a == MotionEvent.ACTION_DOWN)
                    v.animate().scaleX(.95f).scaleY(.95f).setDuration(70);
                else if (a == MotionEvent.ACTION_UP || a == MotionEvent.ACTION_CANCEL) {
                    v.animate().scaleX(1).scaleY(1).setDuration(180);
                    if (a == MotionEvent.ACTION_UP) blip(880);
                }
                return false;
            }
        });
    }

    static void enter(ViewGroup g) {
        for (int i = 0; i < g.getChildCount(); i++) {
            View v = g.getChildAt(i);
            v.setAlpha(0);
            v.setTranslationX(i % 2 == 0 ? -90 : 90);
            v.animate().alpha(1).translationX(0).setStartDelay(i * 55L).setDuration(280);
        }
    }

    static void credits(Activity a, LinearLayout root, String label) {
        int d = (int) a.getResources().getDisplayMetrics().density;
        TextView v = new TextView(a);
        v.setText("\u2605  " + label + "  \u2605\nMFFenix");
        v.setGravity(Gravity.CENTER);
        v.setTextSize(22);
        v.setTextColor(-1);
        v.setTypeface(Phantom.font());
        v.setShadowLayer(14, 0, 0, 0xFFD90012);
        v.setBackground(Phantom.slab(0xFF0B0B0B, 0xFFD90012));
        v.setPadding(16 * d, 20 * d, 16 * d, 20 * d);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = 22 * d;
        root.addView(v, lp);
    }

    static void doubleTap(Activity a, String on, String off) {
        SharedPreferences p = a.getSharedPreferences("p5r", 0);
        boolean v = !p.getBoolean("dtap", true);
        p.edit().putBoolean("dtap", v).commit();
        Toast.makeText(a, v ? on : off, Toast.LENGTH_SHORT).show();
    }

    // raios e brilho da notificacao; a conclusao/platina dura mais
    static void burst(View v, Canvas c, int i, int color) {
        long now = SystemClock.uptimeMillis();
        if (v.getTag() == null) v.setTag(Long.valueOf(now));
        float t = (now - (Long) v.getTag()) / (i == 0 ? 2600f : 900f);
        if (t >= 1) return;
        float u = v.getHeight() / 92f, x = 46 * u, y = v.getHeight() / 2f;
        Paint p = new Paint(1);
        p.setColor(color);
        p.setAlpha((int) (255 * (1 - t)));
        p.setStrokeWidth(3 * u);
        int n = i == 0 ? 24 : 10;
        for (int k = 0; k < n; k++) {
            double a = 2 * Math.PI * k / n + (i == 0 ? t * 2 : 0);
            float r = (28 + 30 * t) * u, e = r + (i == 0 ? 34 : 12) * u * (1 - t);
            c.drawLine(x + r * (float) Math.cos(a), y + r * (float) Math.sin(a),
                    x + e * (float) Math.cos(a), y + e * (float) Math.sin(a), p);
        }
        float s = t * (v.getWidth() + 120 * u) - 60 * u;
        Path path = new Path();
        path.moveTo(s, 0);
        path.lineTo(s + 30 * u, 0);
        path.lineTo(s, v.getHeight());
        path.lineTo(s - 30 * u, v.getHeight());
        path.close();
        p.setColor(0x44FFFFFF);
        c.drawPath(path, p);
        v.postInvalidateOnAnimation();
    }
}
'''
BOOK = r'''package io.github.p5rrecomp;

import android.app.Activity;
import android.app.Dialog;
import android.view.*;
import android.widget.*;
import java.io.File;

/** Tutorial em livro: capitulos com virada de pagina (pt, es, en). */
final class Book {
    static final String[][] PT = {
        {"I · Conquistas", "Desbloqueiam sozinhas, lidas do jogo, e o aviso aparece durante a partida. Ao carregar um save, cada uma é apresentada só uma vez. Corrente e cadeado = bloqueada. O visual segue o Tipo de HUD: PlayStation, Xbox (Gamerscore) ou Switch."},
        {"II · HUD", "Escolha Tipo de HUD e Tema. No editor, ajuste posição, tamanho e opacidade e salve. Em Perfis de HUD, guarde até 3 layouts. Restaurar HUD volta ao padrão."},
        {"III · Controles", "HOME: toque curto pausa; segure 1 s para voltar ao início (o que não foi salvo se perde).\n\nToque duas vezes rápido na área livre da direita para pôr a câmera atrás do personagem. Isso envia o botão B: em menus ele cancela e em batalha ele defende. Dá para desligar no menu."},
        {"IV · Mods", "Cada pasta dentro de mods é um mod. Ligue e desligue pelo botão Mods; conflitos de arquivos são avisados."},
        {"V · Personalização", "Na pasta de dados do app:\nwallpaper.jpg: fundo do menu\nmusic.mp3: música\nachievements/icons/trophy_N.png e achievements/sounds/trophy_N.ogg (N de 0 a 52)\n\nNo menu há ainda atalho, limpar cache e tempo de jogo."},
        {"VI · Créditos", "MFFenix"}};
    static final String[][] ES = {
        {"I · Logros", "Se desbloquean solos, leídos del juego, y el aviso sale durante la partida. Al cargar una partida, cada uno se muestra una sola vez. Cadena y candado = bloqueado. El estilo sigue el tipo de HUD: PlayStation, Xbox (Gamerscore) o Switch."},
        {"II · HUD", "Elige tipo de HUD y tema. En el editor ajusta posición, tamaño y opacidad y guarda. En Perfiles de HUD guardas hasta 3 diseños. Restaurar HUD vuelve al original."},
        {"III · Controles", "HOME: un toque pausa; mantén 1 s para volver al inicio (se pierde lo no guardado).\n\nToca dos veces rápido la zona libre derecha para poner la cámara detrás del personaje. Envía el botón B: en menús cancela y en combate defiende. Se puede desactivar en el menú."},
        {"IV · Mods", "Cada carpeta dentro de mods es un mod. Actívalos con el botón Mods; se avisan los conflictos."},
        {"V · Personalización", "En la carpeta de datos:\nwallpaper.jpg: fondo del menú\nmusic.mp3: música\nachievements/icons/trophy_N.png y achievements/sounds/trophy_N.ogg (N de 0 a 52)\n\nEl menú también tiene acceso directo, limpiar caché y tiempo de juego."},
        {"VI · Créditos", "MFFenix"}};
    static final String[][] EN = {
        {"I · Achievements", "They unlock on their own, read from the game, with a notice during play. Loading a save shows each one once. Chain and padlock = locked. The look follows the HUD type: PlayStation, Xbox (Gamerscore) or Switch."},
        {"II · HUD", "Pick HUD type and theme. In the editor adjust position, size and opacity, then save. HUD profiles keeps up to 3 layouts. Restore HUD resets it."},
        {"III · Controls", "HOME: tap to pause; hold 1 s to return to the menu (unsaved progress is lost).\n\nDouble tap the free right side to move the camera behind the character. It sends the B button: it cancels in menus and guards in battle. You can turn it off in the menu."},
        {"IV · Mods", "Each folder inside mods is a mod. Toggle them with the Mods button; conflicts are reported."},
        {"V · Customization", "In the app data folder:\nwallpaper.jpg: menu background\nmusic.mp3: music\nachievements/icons/trophy_N.png and achievements/sounds/trophy_N.ogg (N 0 to 52)\n\nThe menu also has shortcut, clear cache and play time."},
        {"VI · Credits", "MFFenix"}};

    static void show(Activity a) {
        String l = Launcher.readConfig(new File(Launcher.dataDir(), "config.txt")).get("language");
        if (l == null || l.length() == 0 || l.equals("auto")) l = Lang.device();
        final String[][] pages = l.startsWith("pt") ? PT : l.startsWith("es") ? ES : EN;
        final float d = a.getResources().getDisplayMetrics().density;
        final Dialog dialog = new Dialog(a, android.R.style.Theme_Black_NoTitleBar_Fullscreen);
        final TextView title = Phantom.title(a, "");
        final TextView body = new TextView(a);
        final TextView number = new TextView(a);
        body.setTextSize(17);
        body.setTextColor(0xFF141414);
        body.setPadding(0, (int) (18 * d), 0, (int) (18 * d));
        number.setTextColor(0xFF8A0010);
        number.setGravity(Gravity.CENTER);
        final LinearLayout sheet = new LinearLayout(a);
        sheet.setOrientation(LinearLayout.VERTICAL);
        sheet.setBackgroundColor(0xFFF4EFE6);
        int pad = (int) (22 * d);
        sheet.setPadding(pad, pad, pad, pad);
        sheet.addView(title);
        sheet.addView(body);
        sheet.addView(number);
        final int[] at = {0};
        final Runnable fill = new Runnable() {
            @Override
            public void run() {
                title.setText(pages[at[0]][0]);
                body.setText(pages[at[0]][1]);
                number.setText("— " + (at[0] + 1) + " / " + pages.length + " —");
            }
        };
        fill.run();
        LinearLayout bar = new LinearLayout(a);
        String[] labels = {"\u25c0", "\u2715", "\u25b6"};
        for (int i = 0; i < 3; i++) {
            final int dir = i - 1;
            Button b = new Button(a);
            b.setText(labels[i]);
            b.setTextColor(-1);
            b.setBackground(Phantom.slab(0xFFD90012, 0xFFFFFFFF));
            b.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (dir == 0) { dialog.dismiss(); return; }
                    final int next = at[0] + dir;
                    if (next < 0 || next >= pages.length) return;
                    at[0] = next;
                    Fx.blip(dir > 0 ? 330 : 260);
                    sheet.setCameraDistance(9000 * d);
                    sheet.setPivotX(dir > 0 ? 0 : sheet.getWidth());
                    sheet.animate().rotationY(-90 * dir).setDuration(170).withEndAction(new Runnable() {
                        @Override
                        public void run() {
                            fill.run();
                            sheet.setRotationY(90 * dir);
                            sheet.animate().rotationY(0).setDuration(220);
                        }
                    });
                }
            });
            bar.addView(b, new LinearLayout.LayoutParams(0, -2, 1));
        }
        ScrollView scroll = new ScrollView(a);
        scroll.addView(sheet);
        LinearLayout root = new LinearLayout(a);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xFF0B0B0B);
        root.setPadding(pad, pad, pad, pad);
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        root.addView(bar);
        dialog.setContentView(root);
        dialog.show();
    }
}
'''
Path(J + "Fx.java").write_text(FX, encoding="utf-8")
Path(J + "Book.java").write_text(BOOK, encoding="utf-8")
AJ = J + "Achievements.java"
sub(AJ, "emblem(c, i, 46 * u, h / 2, 27 * u, on);", "emblem(c, i, 46 * u, h / 2, 27 * u, on);\n            if (popup) Fx.burst(this, c, i, color(i));")
sub(AJ, "main.postDelayed(out, 3600);", "main.postDelayed(out, i == 0 ? 6500 : 3600);")
sub(L, "b.setPadding(dp(14), dp(10), dp(14), dp(10));", "b.setPadding(dp(14), dp(10), dp(14), dp(10));\n            Fx.press(b);")
sub(L, 'card(root, t("SISTEMA", "SYSTEM"), s);', 'card(root, t("SISTEMA", "SYSTEM"), s);\n        Fx.credits(this, root, t("Créditos", "Credits"));\n        Fx.enter(root);')
sub(L, 'extra(root, t("Crear acceso directo"', 'extra(root, t("Cámara: toque doble", "Camera: double tap"), 8);\n        extra(root, t("Crear acceso directo"')
sub(L, "if (what == 5)", 'if (what == 8) { Fx.doubleTap(Launcher.this, t("Toque doble: activado", "Double tap: on"), t("Toque doble: desactivado", "Double tap: off")); return; }\n                if (what == 5)')
sub(L, "Phantom.tutorial(Launcher.this);", "Book.show(Launcher.this);")
sub(G, 'env("NX_TAP", "0");', 'env("NX_TAP", "0");\n        env("NX_DTAP", getSharedPreferences("p5r", 0).getBoolean("dtap", true) ? "1" : "0");')
sub(J + "Lang.java", "        // Options\n", '''        // Options
        put("Credits", "Crédits", "Mitwirkende", "Crediti", "Créditos", "クレジット", "크레딧", "制作人员", "製作人員");
        put("Camera: double tap", "Caméra : double appui", "Kamera: Doppeltippen", "Camera: doppio tocco", "Câmera: toque duplo", "カメラ：ダブルタップ", "카메라: 두 번 탭", "镜头：双击", "鏡頭：雙擊");
        put("Double tap: on", "Double appui : activé", "Doppeltippen: an", "Doppio tocco: attivo", "Toque duplo: ligado", "ダブルタップ：オン", "두 번 탭: 켬", "双击：开", "雙擊：開");
        put("Double tap: off", "Double appui : désactivé", "Doppeltippen: aus", "Doppio tocco: disattivo", "Toque duplo: desligado", "ダブルタップ：オフ", "두 번 탭: 끔", "双击：关", "雙擊：關");
''')

# toque duplo no lado direito -> B ("camera para as costas" no campo e nos palacios do Switch)
sub(I, "p.buttons &= ~kHomeButton;", r'''p.buttons &= ~kHomeButton;
    {
        static uint64_t id = 0, seen = 0, last = 0, until = 0;
        static float sx = 0, sy = 0, lx = 0, ly = 0;
        static bool moved = false;
        timespec ts{};
        clock_gettime(CLOCK_MONOTONIC, &ts);
        const uint64_t now = uint64_t(ts.tv_sec) * 1000000000ull + uint64_t(ts.tv_nsec);
        uint64_t cur = 0;
        float x = 0, y = 0;
        for (const auto& t : g_touches)
            if (!t.button && t.x > g_w * 0.5f && (!cur || uint64_t(t.down_ns) == id))
                cur = uint64_t(t.down_ns), x = t.x, y = t.y;
        if (cur && cur != id) id = cur, seen = now, sx = x, sy = y, moved = false;
        if (cur) {
            moved = moved || __builtin_fabsf(x - sx) + __builtin_fabsf(y - sy) > g_h * 0.04f;
        } else if (id) {
            if (moved || now - seen > 250000000ull) {
                last = 0;
            } else if (last && now - last < 350000000ull &&
                       __builtin_fabsf(sx - lx) + __builtin_fabsf(sy - ly) < g_h * 0.15f) {
                until = now + 120000000ull, last = 0;
            } else {
                last = now, lx = sx, ly = sy;
            }
            id = 0;
        }
        const char* on = std::getenv("NX_DTAP");
        if (now < until && !(on && *on == '0')) p.buttons |= 1ull << 1;
    }''')
cpp = Path(I)
cpp.write_text("#include <time.h>\n" + cpp.read_text(encoding="utf-8"), encoding="utf-8")
print("upgrade: OK")
