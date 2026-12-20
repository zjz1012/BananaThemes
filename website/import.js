  // Catalog imports leave the editor's existing auto-saved draft untouched.
  const catalogId = new URLSearchParams(location.search).get("catalog");
  if (!catalogId) offerDraft();
  else (async () => {
    const packages = /*PACKAGES*/[];
    const item = packages.find(t => t.id === catalogId);
    if (!item || !/^packages\/[a-z0-9.-]+\.zip$/.test(item.download)) throw Error("该主题不在本版目录中，请从主题商店重新打开");
    const response = await fetch("../" + item.download);
    if (!response.ok) throw Error("主题包下载失败，HTTP " + response.status);
    const bytes = await response.arrayBuffer();
    const hash = await crypto.subtle.digest("SHA-256", bytes);
    const hex = Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2,"0")).join("");
    if (hex !== item.sha256) throw Error("主题包校验失败");
    await openFiles([new File([bytes], item.id + ".zip")]);
    setStatus("从主题库打开 · 请使用 Export 保存修改，本次不自动保存草稿", "ok");
  })().catch(error => {
    alert("无法导入主题，请手动打开 ZIP。 " + error.message);
    offerDraft();
  });
