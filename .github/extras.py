import re
def sub(p, old, new):
    s = open(p, encoding="utf-8").read()
    assert old in s, "nao encontrado: " + old
    open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))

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

sub(L, 'extra(root, t("Restaurar HUD", "Restore HUD"), 0);', '''File wall = new File(dataDir(), "wallpaper.jpg");
        if (wall.isFile()) root.setBackground(android.graphics.drawable.Drawable.createFromPath(wall.getPath()));
        extra(root, t("Restaurar HUD", "Restore HUD"), 0);
        extra(root, t("Crear acceso directo", "Create shortcut"), 4);''')
sub(L, "if (what == 1) new File", """if (what == 4) {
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
            b.setBackground(shape(0xFF232323, 0xFF5A0A10));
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
        root.setBackgroundColor(0xFF0B0B0B);
        if (root.getParent() instanceof View) ((View) root.getParent()).setBackgroundColor(0xFF0B0B0B);
        for (View v : top) {
            paint(v);
            root.addView(v);
        }
        top[0].setBackgroundColor(0xFFD90012);
        top[0].setPadding(dp(16), dp(10), dp(16), dp(10));
        top[0].setRotation(-1.5f);
        top[2].setBackground(shape(0xFFD90012, 0xFFFFFFFF));
        card(root, t("JUEGO", "GAME"), game);
        card(root, t("CONTROLES Y HUD", "CONTROLS AND HUD"), h);
        card(root, t("MODS Y PARTIDAS", "MODS AND SAVES"), f);
        card(root, t("SISTEMA", "SYSTEM"), s);
    }

    void card(LinearLayout root, String name, java.util.List<View> items) {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setBackground(shape(0xFF161616, 0));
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
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.content.SharedPreferences;
import android.graphics.drawable.GradientDrawable;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.media.MediaPlayer;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import java.io.File;

final class Achievements {
    // 0..43: 15G/bronze; 44..50: 40G/prata; 51: 60G/ouro
    static final String[] N = ("Castle of Lust: Seized|Museum of Vanity: Repossessed|Bank of Gluttony: Cleaned Out|"
        + "Pyramid of Wrath: Plundered|Spaceport of Greed: Obliterated|Casino of Jealousy: Bankrupted|Cruiser of Pride: Capsized|"
        + "The Thorough Trickster|Take Back the Future|Spirit of Rebellion|Phantom Thieves: Assemble!|One Step at a Time|"
        + "Tokyo Tourist|Awakening the Phantom Thieves|I am Thou\u2026|Tactical Teamwork|Let\u2019s Blow It Up|You\u2019d Better Hang On!|"
        + "Technician|The Purpose of a Thief|It\u2019s Showtime!|Jose\u2019s Favorite Customer|The Phantom Philatelist|"
        + "The Deviated Cognition|A Deadly Debut|Efficient Executioner|Intensive Training|Success Built on Sacrifice|"
        + "Accident-Prone|A Grand Experiment|Leblanc Buffer|Punch That Clock!|Batter Up!|Getting the Vapors|Easy Money|"
        + "Going Against the Crane|Trash Into Treasure|Dartslinger|A Hustler\u2019s Journey|A Night in Kichijoji|"
        + "A Serene Experience|Professional Modification|Angler\u2019s Debut|Master of Akihabara|A Most Studious Disguise|"
        + "Pure Perfection|My Closest Partner|True Confidence|Talent Thief|The Search for Power|Unsurpassed Rebel|"
        + "The Path Chosen").split("\\|");

    static int g(int i) { return i < 44 ? 15 : i < 51 ? 40 : 60; }

    static String cup(int i) { return i < 44 ? "Bronze" : i < 51 ? "Silver" : "Gold"; }

    static String style() {
        String s = Launcher.readConfig(new File(Launcher.dataDir(), "config.txt")).get("NX_TOUCH_STYLE");
        return s == null ? "xbox" : s;
    }

    static void show(final Activity a) {
        final SharedPreferences p = a.getSharedPreferences("achievements", 0);
        final String style = style();
        final boolean xbox = style.equals("xbox"), ps = style.equals("playstation");
        CharSequence[] rows = new CharSequence[N.length];
        boolean[] on = new boolean[N.length];
        int count = 0, score = 0;
        for (int i = 0; i < N.length; i++) {
            on[i] = p.getBoolean("a" + i, false);
            rows[i] = N[i] + (xbox ? "  \u00b7  " + g(i) + "G" : ps ? "  \u00b7  " + cup(i) : "");
            if (on[i]) { count++; score += g(i); }
        }
        String head = xbox ? score + "/1000 G \u00b7 " + score / 10 + "%" + (count == N.length ? " \u00b7 \u2b50 100%" : "")
                : ps ? (count == N.length ? "\ud83c\udfc6 Platinum \u00b7 100%" : "\ud83c\udfc6 " + count * 100 / N.length + "%")
                : count + "/" + N.length;
        new AlertDialog.Builder(a, android.R.style.Theme_Material_Dialog_Alert)
            .setTitle(head)
            .setMultiChoiceItems(rows, on, new DialogInterface.OnMultiChoiceClickListener() {
                @Override
                public void onClick(DialogInterface d, int i, boolean checked) {
                    p.edit().putBoolean("a" + i, checked).apply();
                    if (!checked) return;
                    int total = 0;
                    for (int k = 0; k < N.length; k++) if (p.getBoolean("a" + k, false)) total++;
                    popup(a, style, N[i], xbox ? g(i) + "G" : ps ? cup(i) : total + "/" + N.length, total * 100 / N.length);
                    if (total == N.length) {
                        popup(a, style, ps ? "The Phenomenal Phantom Thief" : "100%",
                                xbox ? "1000G" : ps ? "Platinum" : total + "/" + total, 100);
                        play(a, "achv_100", new int[] {523, 659, 784, 1047, 784, 1047, 1319});
                    } else if (i >= 44) play(a, "achv_rare", new int[] {587, 740, 880, 1175});
                    else play(a, "achv_normal", new int[] {784, 1047});
                }
            })
            .setPositiveButton("OK", null)
            .show();
    }

    static void popup(Activity a, String style, String name, String extra, int percent) {
        boolean xbox = style.equals("xbox"), ps = style.equals("playstation");
        float dp = a.getResources().getDisplayMetrics().density;
        TextView v = new TextView(a);
        v.setText("\ud83c\udfc6  " + name + "\n" + extra + "  \u00b7  " + percent + "%");
        v.setTextColor(-1);
        v.setTextSize(15);
        v.setPadding((int) (22 * dp), (int) (12 * dp), (int) (22 * dp), (int) (12 * dp));
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(xbox ? 0xF0107C10 : ps ? 0xF01B1F2A : 0xF0D8202A);
        bg.setCornerRadius((xbox ? 40 : ps ? 6 : 16) * dp);
        v.setBackground(bg);
        Toast t = new Toast(a.getApplicationContext());
        t.setView(v);
        t.setDuration(Toast.LENGTH_LONG);
        t.setGravity(xbox ? Gravity.BOTTOM : ps ? Gravity.TOP | Gravity.RIGHT : Gravity.TOP | Gravity.LEFT,
                xbox ? 0 : (int) (16 * dp), (int) (24 * dp));
        t.show();
    }

    // arquivo do usuario (achv_*.ogg) ou um toque original sintetizado
    static void play(Activity a, String file, int[] notes) {
        File f = new File(Launcher.dataDir(), file + ".ogg");
        if (f.isFile()) {
            MediaPlayer m = MediaPlayer.create(a, android.net.Uri.fromFile(f));
            if (m != null) {
                m.setOnCompletionListener(new MediaPlayer.OnCompletionListener() {
                    @Override
                    public void onCompletion(MediaPlayer x) { x.release(); }
                });
                m.start();
                return;
            }
        }
        int rate = 22050, len = rate / 9;
        short[] pcm = new short[len * notes.length];
        for (int i = 0; i < pcm.length; i++) {
            double fade = 1.0 - (i % len) / (double) len;
            pcm[i] = (short) (9000 * fade * Math.sin(2 * Math.PI * notes[i / len] * i / rate));
        }
        final AudioTrack t = new AudioTrack(AudioManager.STREAM_MUSIC, rate, AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT, pcm.length * 2, AudioTrack.MODE_STATIC);
        t.write(pcm, 0, pcm.length);
        t.play();
        new android.os.Handler().postDelayed(new Runnable() {
            @Override
            public void run() { t.release(); }
        }, 111L * notes.length + 300);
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
