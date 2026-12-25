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
                            "Nuevo: pausa y notas, mods, restaurar HUD, limpiar caché.",
                            "New: pause and notes, mods, restore HUD, clear cache."));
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
        put("New: pause and notes, mods, restore HUD, clear cache.", "Nouveau : pause et notes, mods, restaurer le HUD, vider le cache.", "Neu: Pause und Notizen, Mods, HUD zurücksetzen, Cache leeren.", "Novità: pausa e note, mod, ripristino HUD, pulizia cache.", "Novidades: pausa e notas, mods, restaurar HUD, limpar cache.", "新機能：ポーズとメモ、MOD、HUD初期化、キャッシュ削除", "새 기능: 일시정지와 메모, 모드, HUD 초기화, 캐시 삭제", "新功能：暂停与笔记、模组、恢复HUD、清除缓存", "新功能：暫停與筆記、模組、恢復HUD、清除快取");
''')

# ---- segunda parte: guias, uma mao, papel de parede, musica, atalho, transicao, som
G = J + "GameActivity.java"
sub(G, "private void notes() {", "private void notes(String name, String title) {")
sub(G, '"notes.txt"', "name")
sub(G, r'.setTitle("\ud83d\uddd2")', ".setTitle(title)")
sub(G, "{ notes(); }", r'''{ notes("notes.txt", "\ud83d\uddd2"); }''')
sub(G, "        android.widget.TextView icon =", r'''        String[][] guides = {{"\ud83d\udcd6", "guia-aulas.txt"}, {"\ud83e\udd1d", "guia-social-links.txt"}, {"\ud83c\udccf", "fusoes.txt"}};
        for (final String[] g : guides)
            item(box, g[0], new android.view.View.OnClickListener() {
                @Override
                public void onClick(android.view.View v) { notes(g[1], g[0]); }
            });
        android.widget.TextView icon =''')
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
        extra(root, t("Modo una mano (diálogos)", "One-hand mode (dialogue)"), 3);
        extra(root, t("Crear acceso directo", "Create shortcut"), 4);''')
sub(L, "if (what == 1) new File", """if (what == 3) {
                            File f = new File(dataDir(), "config.txt");
                            java.util.Map<String, String> c = readConfig(f);
                            c.put("NX_TOUCH_LAYOUT", "UP:0.70,0.21,0.048;DOWN:0.70,0.39,0.048;LEFT:0.655,0.30,0.048;"
                                    + "RIGHT:0.745,0.30,0.048;L:0.85,0.08,0.052;ZL:0.85,0.24,0.052");
                            writeConfig(f, c);
                        }
                        if (what == 4) {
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
        put("One-hand mode (dialogue)", "Mode une main (dialogues)", "Einhandmodus (Dialoge)", "Modalità a una mano (dialoghi)", "Modo uma mão (diálogos)", "片手モード（会話）", "한 손 모드(대화)", "单手模式（对话）", "單手模式（對話）");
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
